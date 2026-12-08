# ADR-001: Escolha de RAG em vez de Fine-tuning para o chatbot de políticas do Bytebank

## Status
Aceito

## Contexto
O chatbot precisa responder perguntas sobre políticas de conta, cartão, segurança e suporte, que
mudam com frequência (tarifas, prazos, regras de crédito) e têm diferentes níveis de acesso,
público ou interno.

## a) RAG vs. fine-tuning: trade-offs

| Critério | RAG | Fine-tuning |
|---|---|---|
| Custo de atualização | Baixo, basta reindexar o novo conteúdo | Alto, exige retreino completo a cada mudança de política |
| Infraestrutura | Vector store e API de embeddings/LLM | GPU dedicada para treino, mesmo que pontual |
| Atualização de conhecimento | Quase em tempo real | Defasada entre ciclos de retreino |
| Rastreabilidade | Alta, retorna source_documents por resposta | Baixa, não há como apontar de onde veio a informação |
| Caso de uso ideal | Conhecimento factual que muda (tarifas, prazos, regras) | Estilo e tom de resposta, formatos consistentes de saída |

RAG foi escolhido como mecanismo principal de grounding factual, por atender à exigência de
atualização frequente de tarifas e regras sem custo de retreino. Fine-tuning não é descartado por
completo: pode ser usado no futuro só para ajustar tom e formato de resposta do agente, nunca
como fonte de verdade factual.

## b) Critérios de escolha do modelo de embeddings

A janela de contexto precisa ser suficiente para cobrir o maior chunk de política, até cerca de
500 caracteres, sem necessidade de janelas muito longas. A dimensão do vetor em torno de 384 a
768 equilibra custo de armazenamento no ChromaDB com qualidade de recuperação, o que já é
suficiente para o volume do acervo de políticas (50 registros no piloto, escalável a milhares). O
suporte multilíngue é necessário porque o conteúdo é todo em português e o modelo precisa captar
nuances semânticas do idioma, como a diferença entre anuidade e mensalidade, sem depender de
tradução.

Como a base tem dados classificados como internos, a escolha recaiu sobre um modelo de embeddings
open source, auto-hospedado via HuggingFace, para evitar enviar conteúdo de políticas internas a
uma API de terceiros. Essa decisão está alinhada ao princípio de privacidade e LGPD do documento
de governança.

## c) Estratégia de metadados dos chunks

Cada chunk carrega id (rastreabilidade até o registro original), dominio (por exemplo,
cartao_credito), secao (por exemplo, anuidade) e nivel_acesso (publico ou interno). Esses
metadados permitem filtrar por nível de acesso, configurando o retriever para nunca recuperar
chunks internos quando a pergunta vem de um cliente final, só quando vem de um colaborador
autenticado. Também permitem filtrar por domínio e seção, reduzindo ruído na recuperação ao
restringir a busca a um domínio já classificado pelo roteador multiagente da Etapa 4. E dão
suporte à auditoria: se uma resposta for questionada, dá para rastrear exatamente qual registro
da base original sustentou aquela resposta.
