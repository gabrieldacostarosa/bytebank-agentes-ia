"""
Autor: Gabriel da Costa Rosa

Protótipo simplificado do grafo multiagente do Bytebank com LangGraph.
Requer um LLM configurado (ex.: ChatGoogleGenerativeAI ou ChatOpenAI) para o nó
de classificação de intenção; os agentes especializados aqui são simulados
(respostas fixas) para fins de prototipagem do fluxo.
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END


class AgentState(TypedDict):
    mensagem: str
    classificacao: str
    resposta_agente: str
    resposta_final: str


def no_classificacao(state: AgentState, llm) -> AgentState:
    prompt = (
        "Classifique a mensagem do cliente do Bytebank em exatamente uma das categorias: "
        "conta_corrente, cartao_credito, suporte. Responda apenas com a categoria.\n\n"
        f"Mensagem: {state['mensagem']}"
    )
    resultado = llm.invoke(prompt)
    texto = resultado.content if hasattr(resultado, "content") else str(resultado)
    categoria = texto.strip().lower()
    if categoria not in {"conta_corrente", "cartao_credito", "suporte"}:
        categoria = "suporte"
    return {**state, "classificacao": categoria}


def no_agente_conta_corrente(state: AgentState) -> AgentState:
    return {**state, "resposta_agente": (
        "Agente conta_corrente: posso ajudar com abertura, encerramento, Pix, "
        "empréstimo, investimentos e portabilidade de salário."
    )}


def no_agente_cartao_credito(state: AgentState) -> AgentState:
    return {**state, "resposta_agente": (
        "Agente cartao_credito: posso ajudar com solicitação, anuidade, limite, "
        "fatura, bloqueio e o programa Bytebank Rewards."
    )}


def no_agente_suporte(state: AgentState) -> AgentState:
    return {**state, "resposta_agente": (
        "Agente suporte: posso ajudar com canais de atendimento, reclamações e "
        "prazos de SLA."
    )}


def no_sintese(state: AgentState) -> AgentState:
    resposta_final = (
        f"[Intenção detectada: {state['classificacao']}]\n{state['resposta_agente']}"
    )
    return {**state, "resposta_final": resposta_final}


def rotear(state: AgentState) -> str:
    return state["classificacao"]


def construir_grafo(llm):
    workflow = StateGraph(AgentState)

    workflow.add_node("classificacao", lambda state: no_classificacao(state, llm))
    workflow.add_node("conta_corrente", no_agente_conta_corrente)
    workflow.add_node("cartao_credito", no_agente_cartao_credito)
    workflow.add_node("suporte", no_agente_suporte)
    workflow.add_node("sintese", no_sintese)

    workflow.set_entry_point("classificacao")
    workflow.add_conditional_edges(
        "classificacao",
        rotear,
        {
            "conta_corrente": "conta_corrente",
            "cartao_credito": "cartao_credito",
            "suporte": "suporte",
        },
    )
    workflow.add_edge("conta_corrente", "sintese")
    workflow.add_edge("cartao_credito", "sintese")
    workflow.add_edge("suporte", "sintese")
    workflow.add_edge("sintese", END)

    return workflow.compile()


PERGUNTAS_TESTE = [
    "Quero abrir uma conta corrente, quais documentos preciso?",
    "Qual a anuidade do cartão Platinum?",
    "Quero registrar uma reclamação sobre o atendimento.",
]


if __name__ == "__main__":
    # from langchain_google_genai import ChatGoogleGenerativeAI
    # llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
    # grafo = construir_grafo(llm)
    # print(grafo.get_graph().draw_mermaid())
    # for pergunta in PERGUNTAS_TESTE:
    #     resultado = grafo.invoke({"mensagem": pergunta, "classificacao": "", "resposta_agente": "", "resposta_final": ""})
    #     print(resultado["resposta_final"])
    print("Configure um LLM real e descomente as linhas acima para rodar o grafo.")
