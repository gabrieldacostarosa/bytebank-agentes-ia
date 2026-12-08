"""
Autor: Gabriel da Costa Rosa

Interface mínima em Gradio para o grafo multiagente do Bytebank.
Exibe a resposta final e a classificação de intenção detectada.
"""

import os
import gradio as gr
from grafo_multiagente import construir_grafo


def _construir_llm():
    if os.environ.get("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-1.5-flash")
    if os.environ.get("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini")
    raise RuntimeError(
        "Nenhuma API key encontrada. Configure GOOGLE_API_KEY ou OPENAI_API_KEY "
        "antes de iniciar o app."
    )


grafo = construir_grafo(_construir_llm())


def responder(mensagem: str):
    estado_inicial = {
        "mensagem": mensagem,
        "classificacao": "",
        "resposta_agente": "",
        "resposta_final": "",
    }
    resultado = grafo.invoke(estado_inicial)
    return resultado["classificacao"], resultado["resposta_final"]


with gr.Blocks(title="Bytebank - Assistente Multiagente") as demo:
    gr.Markdown("# Bytebank: Assistente Multiagente (protótipo)")
    entrada = gr.Textbox(label="Sua pergunta")
    botao = gr.Button("Enviar")
    classificacao_saida = gr.Textbox(label="Intenção detectada")
    resposta_saida = gr.Textbox(label="Resposta do agente")

    botao.click(fn=responder, inputs=entrada, outputs=[classificacao_saida, resposta_saida])

if __name__ == "__main__":
    demo.launch()
