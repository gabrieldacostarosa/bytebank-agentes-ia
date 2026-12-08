**Português** | [English](README.md)

# Bytebank: Ecossistema de Agentes de IA

Projeto voltado à formação de Especialista em IA.

## Sobre o projeto

Montei esse projeto para simular a preparação de um ecossistema de agentes de IA para
atendimento digital de um banco fictício, o Bytebank. Ele cobre quatro frentes: governança do
time de IA, arquitetura de um sistema RAG para consulta de políticas internas, um pipeline RAG
com script de avaliação, e uma arquitetura multiagente com roteamento, protocolos A2A/MCP e
pontos de Human-in-the-Loop.

Bancos digitais recebem um volume alto de perguntas repetitivas sobre regras já documentadas,
como tarifas, prazos e políticas de cartão, mas essas regras mudam com frequência. Esse é
justamente o cenário em que RAG resolve melhor que fine-tuning, porque a atualização de
conhecimento não exige retreinar o modelo. E num banco a confiabilidade das respostas
(rastreabilidade, governança, intervenção humana) importa tanto quanto a automação em si.

## Estrutura do repositório

```
bytebank-agentes-ia/
├── data/politicas_bytebank.csv          (base de políticas, dados fictícios)
├── etapa1-governanca/                   (time de IA, carreira em Y, princípios éticos)
├── etapa2-arquitetura-rag/              (diagrama da pipeline, glossário, ADR)
├── etapa3-pipeline-rag/                 (pipeline RAG em Python + avaliação)
└── etapa4-multiagente/                  (arquitetura multiagente, protocolos, grafo + Gradio)
```

## Como executar

```bash
pip install -r etapa3-pipeline-rag/requirements.txt

# Indexa as políticas e testa o retriever (roda sem chave de API)
python etapa3-pipeline-rag/rag_pipeline.py

# Interface multiagente (requer GOOGLE_API_KEY ou OPENAI_API_KEY)
python etapa4-multiagente/app_gradio.py
```

## Tecnologias utilizadas

Python, LangChain, LangGraph, ChromaDB, HuggingFace Embeddings, Gradio, Mermaid/draw.io,
Google Sheets, Markdown.

## Desafios enfrentados

Equilibrar o tamanho dos chunks com a coesão semântica das políticas foi um ponto de atenção,
porque regras interligadas (como a anuidade de um cartão e o critério de isenção dela) não podem
ficar separadas em chunks diferentes sem contexto. Também foi necessário separar com clareza os
dados públicos dos dados internos nos metadados, para permitir que o RAG não exponha a um cliente final
uma regra que deveria ficar restrita a colaboradores. Por fim, desenhar os pontos de
Human-in-the-Loop exigiu cuidado para não transformar o sistema num fluxo totalmente manual: a
intervenção humana ficou reservada às decisões de maior risco, como aprovação de crédito e
contestação de fraude.

## Principais aprendizados

RAG resolve o problema de atualização de conhecimento em domínios regulados sem o custo e a
rigidez do fine-tuning, desde que venha acompanhado de uma boa estratégia de metadados e
re-ranking. E arquiteturas multiagente só escalam de verdade quando os protocolos de comunicação
são explícitos: A2A entre os agentes, MCP para ferramentas e recursos. Sem isso, o sistema tende
a voltar a se comportar como um agente monolítico disfarçado de vários.

## Próximos passos

Ainda falta conectar o pipeline a um LLM real (Gemini ou GPT) e rodar a avaliação completa do
dataset_avaliacao.csv, além de implementar no retriever o filtro por nível de acesso. Também pretendo publicar o diagrama de arquitetura como imagem exportada
e atualizar este README com screenshots do protótipo em Gradio.

## Autoria

[Gabriel da Costa Rosa](https://github.com/gabrieldacostarosa)
