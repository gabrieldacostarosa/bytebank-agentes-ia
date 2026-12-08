**English** | [Português](adr_rag_vs_finetuning.md)

# ADR-001: Choosing RAG over Fine-tuning for the Bytebank policy chatbot

## Status
Accepted

## Context
The chatbot has to answer questions about account, card, security and support policies, which
change often (fees, deadlines, credit rules) and have different access levels, public or
internal.

## a) RAG vs. fine-tuning: trade-offs

| Criterion | RAG | Fine-tuning |
|---|---|---|
| Update cost | Low, just reindex the new content | High, requires full retraining on every policy change |
| Infrastructure | Vector store and embeddings/LLM API | Dedicated GPU for training, even if only occasionally |
| Knowledge freshness | Near real time | Lags between retraining cycles |
| Traceability | High, returns source_documents with each answer | Low, there is no way to point to where the information came from |
| Ideal use case | Factual knowledge that changes (fees, deadlines, rules) | Response style and tone, consistent output formats |

RAG was chosen as the main factual grounding mechanism because it meets the requirement of
frequent updates to fees and rules with no retraining cost. Fine-tuning is not ruled out
entirely: it may be used later only to adjust the agent's tone and response format, never as a
source of factual truth.

## b) Criteria for choosing the embedding model

The context window must be large enough to cover the biggest policy chunk, up to about 500
characters, with no need for very long windows. A vector dimension of around 384 to 768 balances
storage cost in ChromaDB with retrieval quality, which is enough for the size of the policy
collection (50 records in the pilot, scalable to thousands). Multilingual support is required
because all the content is in Portuguese and the model has to capture semantic nuances of the
language, such as the difference between "anuidade" (annual fee) and "mensalidade" (monthly
fee), without relying on translation.

Since the knowledge base contains data classified as internal, the choice was an open source
embedding model, self-hosted through HuggingFace, to avoid sending internal policy content to a
third-party API. This decision follows the privacy and LGPD (Brazil's General Data Protection
Law) principle in the governance document.

## c) Chunk metadata strategy

Each chunk carries id (traceability to the original record), dominio (domain, for example
cartao_credito, credit card), secao (section, for example anuidade, annual fee) and nivel_acesso
(access level: publico, public, or interno, internal). This metadata makes it possible to filter
by access level, configuring the retriever to never return internal chunks when the question
comes from an end customer, only when it comes from an authenticated employee. It also allows
filtering by domain and section, reducing retrieval noise by restricting the search to a domain
already classified by the multi-agent router in stage 4. And it supports auditing: if an answer
is challenged, it is possible to trace exactly which record of the original base supported it.
