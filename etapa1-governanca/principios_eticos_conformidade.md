# Princípios Éticos e Conformidade: Projeto de Agentes de IA do Bytebank

## a) Princípios éticos aplicáveis

Privacidade e LGPD. Dados pessoais de clientes só são processados com base legal adequada. Os
dados classificados como interno no CSV de políticas nunca são expostos a um cliente final pelo
chatbot, só a colaboradores autorizados.

Imparcialidade. As respostas do agente não podem variar de forma discriminatória conforme o
perfil do cliente. Decisões de crédito e de limite continuam sob análise de score, não sob
interpretação livre do LLM.

Transparência. O cliente precisa saber que está falando com um agente de IA, e toda resposta
gerada por RAG deve conseguir indicar a fonte (source_documents) que a embasou.

Explicabilidade. Em decisões sensíveis, como recusa de empréstimo ou bloqueio de cartão, o
sistema precisa indicar qual regra de negócio (chunk ou política) motivou a resposta.

Reprodutibilidade. O pipeline de ingestão, chunking e avaliação precisa ser versionado e
determinístico o suficiente para que a mesma pergunta, sobre a mesma base, produza respostas
consistentes. Isso é essencial para auditoria.

Responsabilidade. Cada decisão automatizada tem um dono, seguindo a lógica da matriz RACI: o
engenheiro de IA responde pela arquitetura, o DPO pela conformidade de dados, e a liderança de
produto pela aceitação do comportamento do sistema em produção.

## b) Alucinações de LLMs: fatores contribuintes e mitigação

Alucinação é a geração de conteúdo plausível e bem estruturado, mas factualmente incorreto ou sem
lastro na base real de conhecimento.

Três fatores contribuem para isso. Primeiro, a ausência de grounding factual: o modelo responde a
partir de padrões estatísticos aprendidos no treinamento, não de uma fonte verificável da política
vigente do Bytebank. Segundo, a ambiguidade ou a falta de contexto na pergunta, que leva o modelo a
preencher lacunas com informação inventada, soando coerente mesmo quando está errado. Terceiro,
dados desatualizados ou conflitantes na base indexada: se o índice RAG não reflete a versão mais
recente de uma política, como uma mudança de tarifa, o modelo pode recuperar e apresentar como
atual uma regra que já foi revogada.

Para mitigar esse risco, o projeto adota duas técnicas principais. A primeira é exigir
source_documents em toda resposta sobre política interna: se não houver chunk relevante recuperado
acima de um limiar de similaridade, o agente assume que não tem informação suficiente, em vez de
inferir. A segunda é o re-ranking por LLM, que reduz o risco de a resposta se basear num chunk
recuperado por similaridade textual mas semanticamente irrelevante, priorizando os trechos
realmente pertinentes antes da geração final.

## c) Os quatro pilares do LLM Ops aplicados ao contexto bancário

Gerenciamento. Versionamento da base de conhecimento, dos embeddings e dos prompts dos agentes,
com controle de qual versão de política está em produção, auditável pelo Banco Central se
necessário.

Otimização. Ajuste dos parâmetros de chunking (chunk_size, chunk_overlap), do k do retriever e do
re-ranking, buscando equilíbrio entre custo em tokens e precisão nas respostas sobre tarifas,
prazos e regras de crédito.

Automação. Pipelines de reindexação automática quando a base de políticas é atualizada, e testes
de regressão com o dataset de avaliação da Etapa 3 a cada mudança no pipeline.

Qualidade. Monitoramento contínuo da taxa de acerto via LLM como juiz, revisão humana amostral de
respostas sobre temas sensíveis (crédito, fraude, LGPD) e escalonamento para Human-in-the-Loop nos
cenários definidos na Etapa 4.
