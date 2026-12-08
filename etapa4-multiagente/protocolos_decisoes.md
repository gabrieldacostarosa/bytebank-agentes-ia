# Protocolos e Decisões: Arquitetura Multiagente Bytebank

## a) A2A vs. MCP

| Critério | A2A (Agent-to-Agent) | MCP (Model Context Protocol) |
|---|---|---|
| Foco | Comunicação entre agentes autônomos, supervisor e agentes especializados | Conexão entre um agente e ferramentas ou dados externos |
| Statefulness | Pode ser stateful, mantém conversa entre agentes | Tipicamente stateless por chamada de ferramenta ou recurso |
| Complexidade | Maior, negocia capacidades via Agent Cards, lida com múltiplos agentes | Menor, interface padronizada de tools, resources e prompts |
| Caso de uso no Bytebank | Supervisor roteia a pergunta da cliente ao agente cartao_credito | O agente cartao_credito usa MCP para chamar consultar_fatura |

No Bytebank, A2A é usado entre o BFA (o supervisor) e os três agentes especializados. MCP é usado
dentro de cada agente especializado para acessar ferramentas (mutações) e recursos (leituras) do
sistema bancário.

## b) Mecanismos de conectividade do A2A

No polling, o solicitante consulta periodicamente se a tarefa terminou. É simples, mas gera
atraso e tráfego desnecessário. No SSE/streaming, o agente especializado envia atualizações
conforme progride, o que é adequado para respostas longas, como uma simulação de empréstimo com
várias etapas de cálculo. No webhook, o agente especializado notifica o supervisor quando termina,
o que funciona bem para tarefas assíncronas longas, como uma análise de crédito que depende de um
serviço externo.

No Bytebank, os agentes conta_corrente e suporte usam SSE/streaming, por lidarem com respostas
conversacionais diretas. O agente cartao_credito usa webhook no fluxo de aprovação de crédito,
porque a análise pode levar minutos e envolve intervenção humana.

## c) Os três tipos de memória aplicados ao chatbot bancário

A memória semântica é o conhecimento factual e estável: as políticas do Bytebank indexadas no
RAG. Não muda por sessão, é a base de conhecimento compartilhada por todos os agentes.

A memória episódica é o histórico da conversa específica com aquele cliente, como já ter
perguntado sobre o limite do cartão nesta mesma sessão. Serve para manter coerência na conversa
sem precisar repetir contexto a cada turno.

A memória procedural é o "como fazer": o próprio fluxo de decisão do agente, os passos do ReAct,
as regras de quando acionar Human-in-the-Loop. Está embutida na lógica e no prompt do agente, não
nos dados recuperados.

## d) Fluxo de Human-in-the-Loop: aprovação de cartão Platinum

O cliente solicita o cartão Platinum pelo agente cartao_credito. O agente verifica os critérios
automáticos (renda mínima de R$15.000 ou investimentos acima de R$100.000). Se esses critérios não
forem atendidos de forma clara, num caso-limite, o grafo é pausado com interrupt_before no nó de
aprovação final.

Nesse ponto é capturado um snapshot do estado (AgentState), preservando toda a conversa e os dados
coletados até ali, para depuração e para retomada posterior. Um analista humano revisa o caso e os
dados do snapshot, e registra a decisão: aprovar, negar ou pedir mais informações. O grafo retoma a
partir do snapshot com a decisão humana injetada no estado, seguindo para o nó de síntese que
comunica o resultado final ao cliente, ou é cancelado, caso a decisão seja negar definitivamente.
