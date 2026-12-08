"""
Autor: Gabriel da Costa Rosa

Avalia o pipeline RAG contra o dataset_avaliacao.csv usando LLM-como-juiz.
Gera resultados_avaliacao.md com a tabela comparativa com/sem RAG.
Requer um LLM configurado (ver rag_pipeline.py).
"""

import pandas as pd
from rag_pipeline import carregar_documentos, dividir_e_enriquecer, construir_vector_store, comparar_com_sem_rag

DATASET_PATH = "dataset_avaliacao.csv"


def julgar_resposta(llm, pergunta: str, esperada: str, obtida: str) -> bool:
    prompt = (
        f"Pergunta: {pergunta}\n"
        f"Resposta esperada (gabarito): {esperada}\n"
        f"Resposta obtida: {obtida}\n\n"
        "A resposta obtida está correta em relação ao gabarito? Responda apenas SIM ou NAO."
    )
    resultado = llm.invoke(prompt)
    texto = resultado.content if hasattr(resultado, "content") else str(resultado)
    return texto.strip().upper().startswith("SIM")


def rodar_avaliacao(llm):
    documentos = carregar_documentos()
    chunks = dividir_e_enriquecer(documentos)
    vector_store = construir_vector_store(chunks)

    df = pd.read_csv(DATASET_PATH)
    linhas = []
    acertos_com_rag = 0
    acertos_sem_rag = 0

    for _, row in df.iterrows():
        # o dataset inclui perguntas sobre regras internas, então avalia como colaborador
        comparacao = comparar_com_sem_rag(llm, vector_store, row["pergunta"], nivel_acesso="interno")
        correto_com_rag = julgar_resposta(llm, row["pergunta"], row["resposta_esperada"], comparacao["resposta_com_rag"])
        correto_sem_rag = julgar_resposta(llm, row["pergunta"], row["resposta_esperada"], comparacao["resposta_sem_rag"])

        acertos_com_rag += int(correto_com_rag)
        acertos_sem_rag += int(correto_sem_rag)

        linhas.append({
            "id": row["id"],
            "pergunta": row["pergunta"],
            "acertou_sem_rag": correto_sem_rag,
            "acertou_com_rag": correto_com_rag,
        })

    total = len(df)
    print(f"Acurácia sem RAG: {acertos_sem_rag}/{total} ({acertos_sem_rag/total:.0%})")
    print(f"Acurácia com RAG: {acertos_com_rag}/{total} ({acertos_com_rag/total:.0%})")
    return linhas, acertos_sem_rag / total, acertos_com_rag / total


if __name__ == "__main__":
    # from langchain_google_genai import ChatGoogleGenerativeAI
    # llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
    # rodar_avaliacao(llm)
    print("Configure um LLM real e descomente as linhas acima para rodar a avaliação.")
