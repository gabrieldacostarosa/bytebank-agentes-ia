# Resultados da Avaliação: Pipeline RAG Bytebank

Esta tabela ainda não foi preenchida com uma execução real. Falta rodar avaliar_pipeline.py com
um LLM configurado (ChatGoogleGenerativeAI ou ChatOpenAI) e um ambiente com as dependências do
requirements.txt instaladas. O modelo abaixo é só a estrutura que o script já gera: id da
pergunta, se acertou sem RAG e se acertou com RAG.

| id | Pergunta | Acertou sem RAG | Acertou com RAG |
|----|----------|:---:|:---:|
| 1 | Qual o limite de transferência via Pix no período noturno? | | |
| 2 | Qual a anuidade do cartão Gold e como ela pode ser isentada? | | |
| 3 | Em quanto tempo um vazamento de dados deve ser comunicado à ANPD? | | |
| 4 | Qual o prazo para encerrar uma conta corrente? | | |
| 5 | Quais os limites máximos de cada modalidade de cartão? | | |
| 6 | O que acontece se eu não pagar o valor mínimo da fatura? | | |
| 7 | Quanto tempo tenho para contestar uma transação não reconhecida? | | |
| 8 | Qual o SLA para um chamado de prioridade crítica? | | |

Acurácia sem RAG: a preencher.
Acurácia com RAG: a preencher.

## O que esperar ao rodar de verdade

Perguntas sobre valores específicos do Bytebank, como tarifas exatas, prazos regulatórios e
limites por modalidade de cartão, tendem a falhar sem RAG, porque esses dados são proprietários e
não fazem parte do conhecimento geral do modelo. Sem contexto recuperado, o modelo tende a
arriscar um valor plausível, mas que pode estar errado. Com RAG, cada resposta fica ancorada em um
chunk real da base de políticas, com source_documents citável, o que deve puxar a acurácia pra
cima. Mas isso é uma expectativa baseada no desenho do pipeline, não um resultado medido. Só rodando
é que dá pra saber o número de verdade.
