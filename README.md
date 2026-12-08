**English** | [Português](README.pt-BR.md)

# Bytebank: AI Agent Ecosystem

A project from an AI Specialist learning track.

## About

I built this project to simulate the groundwork for an AI agent ecosystem serving the digital
support channels of Bytebank, a fictional bank. It covers four areas: AI team governance, the
architecture of a RAG system for querying internal policies, a RAG pipeline with an evaluation
script, and a multi-agent architecture with routing, A2A/MCP protocols and Human-in-the-Loop
checkpoints.

Digital banks receive a high volume of repetitive questions about rules that are already
documented, such as fees, deadlines and card policies, but those rules change often. This is
where RAG works better than fine-tuning, because updating knowledge does not require retraining
the model. In banking, answer reliability (traceability, governance, human intervention) also
matters as much as the automation itself.

The code, sample data and most documents are written in Portuguese. These key documents are also
available in English:

- [ADR-001: RAG vs. fine-tuning](etapa2-arquitetura-rag/adr_rag_vs_finetuning.en.md)
- [Multi-agent protocols and decisions](etapa4-multiagente/protocolos_decisoes.en.md)
- [Ethical principles and compliance](etapa1-governanca/principios_eticos_conformidade.en.md)

## Repository structure

```
bytebank-agentes-ia/
├── data/politicas_bytebank.csv          (policy knowledge base, fictional data)
├── etapa1-governanca/                   (stage 1: AI team, dual career ladder, ethical principles)
├── etapa2-arquitetura-rag/              (stage 2: pipeline diagram, glossary, ADR)
├── etapa3-pipeline-rag/                 (stage 3: RAG pipeline in Python + evaluation)
└── etapa4-multiagente/                  (stage 4: multi-agent architecture, protocols, graph + Gradio)
```

## Getting started

```bash
pip install -r etapa3-pipeline-rag/requirements.txt

# Index the policies and test the retriever (no API key needed)
python etapa3-pipeline-rag/rag_pipeline.py

# Multi-agent interface (requires GOOGLE_API_KEY or OPENAI_API_KEY)
python etapa4-multiagente/app_gradio.py
```

## Tech stack

Python, LangChain, LangGraph, ChromaDB, HuggingFace Embeddings, Gradio, Mermaid/draw.io,
Google Sheets, Markdown.

## Challenges

Balancing chunk size against the semantic cohesion of the policies needed attention, because
related rules (such as a card's annual fee and the condition for waiving it) cannot be split
into separate chunks without context. Public and internal data also had to be clearly separated
in the metadata, so that the RAG system can avoid exposing staff-only rules to customers.
Finally, designing the Human-in-the-Loop checkpoints required care not to turn the system into a
fully manual flow: human intervention is reserved for the highest-risk decisions, such as credit
approval and fraud disputes.

## Key takeaways

RAG solves the knowledge update problem in regulated domains without the cost and rigidity of
fine-tuning, as long as it comes with a sound metadata and re-ranking strategy. Multi-agent
architectures only scale when communication protocols are explicit: A2A between agents, MCP for
tools and resources. Without that, the system tends to behave like a monolithic agent disguised
as several.

## Next steps

The pipeline still needs to be connected to a real LLM (Gemini or GPT) to run the full
evaluation on dataset_avaliacao.csv, and the retriever still needs an access-level filter. I also
plan to publish the architecture diagram as an exported image and add screenshots of the Gradio
prototype to this README.

## Author

[Gabriel da Costa Rosa](https://github.com/gabrieldacostarosa)
