**English** | [Português](protocolos_decisoes.md)

# Protocols and Decisions: Bytebank Multi-Agent Architecture

## a) A2A vs. MCP

| Criterion | A2A (Agent-to-Agent) | MCP (Model Context Protocol) |
|---|---|---|
| Focus | Communication between autonomous agents, supervisor and specialized agents | Connection between an agent and external tools or data |
| Statefulness | Can be stateful, keeps a conversation between agents | Typically stateless per tool or resource call |
| Complexity | Higher, negotiates capabilities through Agent Cards, handles multiple agents | Lower, standardized interface of tools, resources and prompts |
| Use case at Bytebank | The supervisor routes the customer's question to the cartao_credito (credit card) agent | The cartao_credito agent uses MCP to call consultar_fatura (get statement) |

At Bytebank, A2A is used between the BFA (Backend for Agents, the supervisor) and the three
specialized agents. MCP is used inside each specialized agent to access the banking system's
tools (mutations) and resources (reads).

## b) A2A connectivity mechanisms

With polling, the requester checks periodically whether the task has finished. It is simple, but
adds delay and unnecessary traffic. With SSE/streaming, the specialized agent sends updates as it
progresses, which suits long answers, such as a loan simulation with several calculation steps.
With a webhook, the specialized agent notifies the supervisor when it finishes, which works well
for long asynchronous tasks, such as a credit analysis that depends on an external service.

At Bytebank, the conta_corrente (checking account) and suporte (support) agents use
SSE/streaming, since they handle direct conversational answers. The cartao_credito agent uses a
webhook in the credit approval flow, because the analysis can take minutes and involves human
intervention.

## c) The three types of memory applied to a banking chatbot

Semantic memory is factual, stable knowledge: the Bytebank policies indexed in the RAG system. It
does not change per session and is the knowledge base shared by all agents.

Episodic memory is the history of the specific conversation with that customer, such as having
already asked about the card limit in the same session. It keeps the conversation coherent
without repeating context on every turn.

Procedural memory is the "how to": the agent's own decision flow, the ReAct steps and the rules
for when to trigger Human-in-the-Loop. It is built into the agent's logic and prompt, not into
the retrieved data.

## d) Human-in-the-Loop flow: Platinum card approval

The customer requests the Platinum card through the cartao_credito agent. The agent checks the
automatic criteria (minimum income of R$15,000 or investments above R$100,000). If these criteria
are not clearly met, in a borderline case, the graph is paused with interrupt_before on the final
approval node.

At this point a snapshot of the state (AgentState) is captured, preserving the whole conversation
and the data collected so far, for debugging and for resuming later. A human analyst reviews the
case and the snapshot data and records the decision: approve, deny or ask for more information.
The graph resumes from the snapshot with the human decision injected into the state, moving on to
the synthesis node that tells the customer the final result, or it is cancelled if the decision
is a definitive denial.
