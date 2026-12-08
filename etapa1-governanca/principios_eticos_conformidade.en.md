**English** | [Português](principios_eticos_conformidade.md)

# Ethical Principles and Compliance: Bytebank AI Agents Project

## a) Applicable ethical principles

Privacy and LGPD (Brazil's General Data Protection Law). Customers' personal data is only
processed with an adequate legal basis. Data classified as interno (internal) in the policy CSV
is never exposed to an end customer by the chatbot, only to authorized employees.

Fairness. The agent's answers must not vary in a discriminatory way according to the customer's
profile. Credit and limit decisions remain subject to score analysis, not to the LLM's free
interpretation.

Transparency. Customers need to know they are talking to an AI agent, and every answer generated
by RAG must be able to indicate the source (source_documents) that supported it.

Explainability. In sensitive decisions, such as a loan refusal or a card block, the system needs
to indicate which business rule (chunk or policy) led to the answer.

Reproducibility. The ingestion, chunking and evaluation pipeline needs to be versioned and
deterministic enough for the same question, over the same base, to produce consistent answers.
This is essential for auditing.

Accountability. Every automated decision has an owner, following the logic of the RACI matrix:
the AI engineer answers for the architecture, the DPO for data compliance, and product leadership
for accepting the system's behavior in production.

## b) LLM hallucinations: contributing factors and mitigation

A hallucination is the generation of plausible, well-structured content that is factually wrong
or unsupported by the actual knowledge base.

Three factors contribute to it. First, the lack of factual grounding: the model answers from
statistical patterns learned in training, not from a verifiable source of Bytebank's current
policy. Second, ambiguity or missing context in the question, which leads the model to fill the
gaps with invented information that sounds coherent even when wrong. Third, outdated or
conflicting data in the indexed base: if the RAG index does not reflect the latest version of a
policy, such as a fee change, the model may retrieve a revoked rule and present it as current.

To mitigate this risk, the project adopts two main techniques. The first is requiring
source_documents in every answer about internal policy: if no relevant chunk is retrieved above a
similarity threshold, the agent states that it does not have enough information instead of
inferring. The second is LLM re-ranking, which reduces the risk of basing the answer on a chunk
retrieved for textual similarity but semantically irrelevant, by prioritizing the truly relevant
passages before the final generation.

## c) The four pillars of LLM Ops applied to banking

Management. Versioning of the knowledge base, embeddings and agent prompts, with control over
which policy version is in production, auditable by the Central Bank of Brazil if needed.

Optimization. Tuning the chunking parameters (chunk_size, chunk_overlap), the retriever's k and
re-ranking, seeking a balance between token cost and accuracy in answers about fees, deadlines
and credit rules.

Automation. Automatic reindexing pipelines when the policy base is updated, and regression tests
with the stage 3 evaluation dataset on every pipeline change.

Quality. Continuous monitoring of the accuracy rate using an LLM as judge, sampled human review
of answers on sensitive topics (credit, fraud, LGPD) and escalation to Human-in-the-Loop in the
scenarios defined in stage 4.
