"""
Autor: Gabriel da Costa Rosa

Pipeline RAG funcional para consulta de políticas internas do Bytebank.

Requer uma chave de API configurada via variável de ambiente para o LLM escolhido
(ex.: GOOGLE_API_KEY para ChatGoogleGenerativeAI, ou OPENAI_API_KEY para ChatOpenAI).
Embeddings usam um modelo open source (HuggingFace) por rodar localmente e não enviar
dados sensíveis (nivel_acesso='interno') a uma API externa de terceiros.
"""

import os
import pandas as pd
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "politicas_bytebank.csv")
PERSIST_DIR = os.path.join(os.path.dirname(__file__), "chroma_bytebank")

CATEGORIAS_PALAVRAS_CHAVE = {
    "tarifas": ["tarifa", "anuidade", "taxa", "juros", "multa"],
    "seguranca": ["senha", "autenticação", "fraude", "lgpd", "token", "mfa"],
    "abertura": ["abrir", "abertura", "cpf", "documento"],
    "cartao": ["cartão", "platinum", "gold", "silver", "fatura", "limite"],
    "rh": ["colaborador", "férias", "home office", "treinamento"],
    "suporte": ["atendimento", "reclamação", "ouvidoria", "sla", "chamado"],
}


def categorizar(texto: str) -> str:
    texto_lower = texto.lower()
    for categoria, palavras in CATEGORIAS_PALAVRAS_CHAVE.items():
        if any(palavra in texto_lower for palavra in palavras):
            return categoria
    return "geral"


def carregar_documentos() -> list[Document]:
    df = pd.read_csv(CSV_PATH)
    documentos = []
    for _, row in df.iterrows():
        documentos.append(
            Document(
                page_content=row["conteudo"],
                metadata={
                    "id": int(row["id"]),
                    "dominio": row["dominio"],
                    "secao": row["secao"],
                    "nivel_acesso": row["nivel_acesso"],
                },
            )
        )
    return documentos


def dividir_e_enriquecer(documentos: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(documentos)
    for chunk in chunks:
        chunk.metadata["categoria"] = categorizar(chunk.page_content)
    return chunks


def construir_vector_store(chunks: list[Document]) -> Chroma:
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=PERSIST_DIR,
        # ids estáveis evitam chunks duplicados quando o script roda mais de uma vez
        ids=[f"{chunk.metadata['id']}-{posicao}" for posicao, chunk in enumerate(chunks)],
    )
    return vector_store


PERGUNTAS_TESTE = [
    "Qual o limite de transferência via Pix no período noturno?",
    "Qual a anuidade do cartão Gold e como ela pode ser isentada?",
    "Como funciona a autenticação de segurança no aplicativo e o que a LGPD exige do Bytebank?",
]


def criar_retriever(vector_store: Chroma, k: int, nivel_acesso: str = "publico"):
    """Só quem é "interno" (colaborador autenticado) enxerga a base inteira.

    Qualquer outro valor cai no filtro público. O nível deve vir da autenticação,
    nunca do texto digitado pelo usuário.
    """
    search_kwargs = {"k": k}
    if nivel_acesso != "interno":
        search_kwargs["filter"] = {"nivel_acesso": "publico"}
    return vector_store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)


def testar_retriever(vector_store: Chroma, nivel_acesso: str = "publico"):
    retriever = criar_retriever(vector_store, k=4, nivel_acesso=nivel_acesso)
    for pergunta in PERGUNTAS_TESTE:
        print(f"\n=== Pergunta: {pergunta} ===")
        resultados = retriever.invoke(pergunta)
        for doc in resultados:
            print(f"- [{doc.metadata['dominio']}/{doc.metadata['secao']}] "
                  f"(nivel_acesso={doc.metadata['nivel_acesso']}): {doc.page_content[:120]}...")


def rag_com_reranking(vector_store: Chroma, llm, pergunta: str, nivel_acesso: str = "publico") -> dict:
    retriever = criar_retriever(vector_store, k=8, nivel_acesso=nivel_acesso)
    candidatos = retriever.invoke(pergunta)

    prompt_rerank = ChatPromptTemplate.from_template(
        "Pergunta: {pergunta}\n\nTrecho (id={id_chunk}): {trecho}\n\n"
        "Atribua um score de relevância de 0 a 1 para este trecho responder à pergunta. "
        "Responda apenas com o número."
    )
    scored = []
    for doc in candidatos:
        resposta = llm.invoke(
            prompt_rerank.format(
                pergunta=pergunta,
                id_chunk=doc.metadata["id"],
                trecho=doc.page_content,
            )
        )
        texto_resposta = resposta.content if hasattr(resposta, "content") else str(resposta)
        try:
            score = float(texto_resposta.strip().replace(",", "."))
        except ValueError:
            score = 0.0
        scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    top4 = [doc for _, doc in scored[:4]]

    contexto = "\n\n".join(f"[{d.metadata['dominio']}/{d.metadata['secao']}] {d.page_content}" for d in top4)
    prompt_final = ChatPromptTemplate.from_template(
        "Você é o assistente de políticas internas do Bytebank. Responda à pergunta do usuário "
        "usando APENAS o contexto abaixo. Se o contexto não for suficiente, diga que não possui "
        "informação suficiente.\n\nContexto:\n{contexto}\n\nPergunta: {pergunta}\n\nResposta:"
    )
    resposta_final = llm.invoke(prompt_final.format(contexto=contexto, pergunta=pergunta))

    return {
        "pergunta": pergunta,
        "resposta": resposta_final.content if hasattr(resposta_final, "content") else str(resposta_final),
        "source_documents": top4,
    }


def comparar_com_sem_rag(llm, vector_store: Chroma, pergunta: str, nivel_acesso: str = "publico") -> dict:
    sem_rag = llm.invoke(f"Responda à pergunta do cliente sobre o Bytebank: {pergunta}")
    com_rag = rag_com_reranking(vector_store, llm, pergunta, nivel_acesso)
    return {
        "pergunta": pergunta,
        "resposta_sem_rag": sem_rag.content if hasattr(sem_rag, "content") else str(sem_rag),
        "resposta_com_rag": com_rag["resposta"],
        "fontes_com_rag": [d.metadata["id"] for d in com_rag["source_documents"]],
    }


if __name__ == "__main__":
    documentos = carregar_documentos()
    chunks = dividir_e_enriquecer(documentos)
    print(f"{len(documentos)} documentos carregados, {len(chunks)} chunks gerados.")

    vector_store = construir_vector_store(chunks)
    testar_retriever(vector_store)

    # Para rodar a comparação com/sem RAG, configure um LLM real, ex.:
    # from langchain_google_genai import ChatGoogleGenerativeAI
    # llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
    # resultado = comparar_com_sem_rag(llm, vector_store, PERGUNTAS_TESTE[0])
    # print(resultado)
