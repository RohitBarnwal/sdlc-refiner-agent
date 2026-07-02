# ADK Agents and the A2A (Agent-to-Agent) Protocol Guide

This guide provides a comprehensive overview of how **ADK (Agent Development Kit) Agents** are structured, how they execute internally, and how the **A2A (Agent-to-Agent) Protocol** enables them to collaborate in a distributed, multi-agent ecosystem.

---

## 1. Anatomy of an ADK Agent

An agent built using the Google ADK (Agent Development Kit) is an autonomous software entity capable of perceiving its environment, reasoning about goals, and taking actions. It is fundamentally composed of four core pillars:

```
  +-------------------------------------------------------------+
  |                          ADK AGENT                          |
  |                                                             |
  |   +-------------------+             +-------------------+   |
  |   |    LLM / BRAIN    |<----------->|   MEMORY / STATE  |   |
  |   | (Reason & Decide) |             | (History & Context|   |
  |   +-------------------+             +-------------------+   |
  |             ^                                 ^             |
  |             |                                 |             |
  |             v                                 v             |
  |   +-----------------------------------------------------+   |
  |   |                ORCHESTRATOR / LOOP                  |   |
  |   |                 (Execution Flow)                    |   |
  |   +-----------------------------------------------------+   |
  |                             |                               |
  |                             v                               |
  |                   +-------------------+                     |
  |                   |   TOOLS / ACTORS  |                     |
  |                   | (External APIs)   |                     |
  |                   +-------------------+                     |
  +-------------------------------------------------------------+
```

### A. LLM (Large Language Model / Brain)
*   **Role:** The cognitive engine of the agent.
*   **Function:** It is configured with system instructions, persona guidelines, and few-shot examples (prompts). It processes inputs, maintains reasoning chains, and decides whether to output a final answer or call a specific tool to gather more information.

### B. Tools (Capabilities / Action Space)
*   **Role:** The agent's hands and eyes to interact with the physical or digital world.
*   **Function:** Tools are Python functions or API endpoints registered with the agent. Each tool has a clear, declarative schema (name, description, input/output types). The LLM reads these schemas to understand what tools are available and how to formulate parameters to invoke them.
*   *Examples:* Database queries, web page loaders, API clients, file system writers.

### C. Memory & State Management
*   **Role:** The short-term and long-term memory of the agent.
*   **Function:**
    *   **Short-term memory:** Keeps track of the immediate conversation history and intermediate tool execution results (the scratchpad) within a single session.
    *   **Long-term memory:** Can persist user preferences, historical interactions, or document databases across multiple sessions.
    *   **State:** Holds session variables, tokens, and context needed during execution.

### D. Orchestrator (Control Loop)
*   **Role:** The execution runtime that drives the agentic loop.
*   **Function:** It manages the **ReAct (Reasoning and Acting)** loop. It takes user input, passes it to the LLM, parses the LLM's request for tool execution, runs the tool, appends the tool's output back to the context, and feeds it back to the LLM until the LLM decides it has enough information to formulate a final response.

---

## 2. Internal Agent Execution Loop (ReAct)

Below is a detailed sequence of how an ADK agent executes a task using the ReAct framework.

```mermaid
graph TD
    Start([User Prompt Received]) --> InitState[Initialize Agent State & History]
    InitState --> RunLLM[Invoke LLM with Prompt + Tools Schemas + History]
    RunLLM --> AnalyzeResponse{LLM Output Type?}
    
    AnalyzeResponse -- "Tool Call (Action)" --> ExtractParams[Extract Tool Name & Arguments]
    ExtractParams --> ExecuteTool[Execute Tool Function Locally/Remotely]
    ExecuteTool --> AppendResult[Append Tool Output to Conversation History]
    AppendResult --> RunLLM
    
    AnalyzeResponse -- "Final Response (Answer)" --> ReturnAnswer([Return Response to User])
```

---

## 3. The Agent-to-Agent (A2A) Protocol

When tasks become too large or complex for a single agent, monolithic designs fail due to prompt-window limits, context dilution, or security segregation. The **A2A (Agent-to-Agent) Protocol** solves this by defining standard interfaces and messaging schemas that allow specialized agents to discover, communicate, and collaborate.

In an A2A ecosystem, **an agent can register another agent as a tool.**

```
+-----------------------------------------------------------------+
|                        A2A MESH NETWORK                         |
|                                                                 |
|                      +------------------+                       |
|                      | Conductor Agent  |                       |
|                      |  (Orchestrator)  |                       |
|                      +------------------+                       |
|                         /            \                          |
|      (A2A Protocol)    /              \   (A2A Protocol)        |
|                       v                v                        |
|            +------------------+    +-------------------+        |
|            |  Spanner Agent   |    | Confluence Agent  |        |
|            | (Database Spec)  |    |  (Export Spec)    |        |
|            +------------------+    +-------------------+        |
+-----------------------------------------------------------------+
```

### Key Pillars of the A2A Protocol

1.  **Universal Discovery & Registration:**
    *   Agents publish their capabilities, API schemas, and metadata to an Agent Registry (e.g., Gemini Enterprise).
    *   Other agents can query the registry to dynamically find specialist agents suited for a specific sub-task.

2.  **Standardized Message Format (A2A Schema):**
    *   Standardizes how requests (prompts, structured variables) and responses (text, structured JSON, artifacts) are passed between agents.
    *   Typically operates over high-performance protocols like **gRPC** or standard **HTTPS (REST)** with standardized Cloud Events or Agentic API wrappers.

3.  **Context & Security Propagation:**
    *   Ensures security credentials, user tokens, tracing IDs, and session contexts are forwarded securely downstream from the parent agent to the child agent.
    *   Maintains auditability and lineage: You can trace an execution path from the user's initial prompt down to the specific sub-agent that executed a database query.

4.  **Delegation & Escalation Handshake:**
    *   **Delegation:** A parent agent hands over a sub-task and waits for the result (Synchronous or Asynchronous).
    *   **Escalation:** If a child agent cannot fulfill a request, it returns a structured error or requests clarification, which the parent agent handles or passes back to the user.

---

## 4. Multi-Agent A2A Collaboration Flow

This diagram illustrates a real-world scenario where a user asks to refine a user story and publish it. The **Conductor Agent** coordinates with two downstream specialist agents using the A2A protocol:

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Client
    participant Conductor as Conductor Agent (SDLC Refiner)
    participant Spanner as Spanner Query Agent
    participant Confluence as Confluence Export Agent

    User->>Conductor: "Refine story #104 and post to Wiki"
    Note over Conductor: Brain decides: Needs to fetch story #104.
    
    Conductor->>Spanner: A2A Request: fetch_story_details(story_id=104)
    Note over Spanner: Querying Spanner Database...
    Spanner-->>Conductor: A2A Response: Story details (JSON)
    
    Note over Conductor: Brain refines the story criteria based on instructions.
    Note over Conductor: Brain decides: Needs to export refined story.

    Conductor->>Confluence: A2A Request: export_page(title="Refined Story 104", content=...)
    Note over Confluence: Creating Confluence Page...
    Confluence-->>Conductor: A2A Response: Success (Page URL)

    Conductor-->>User: "Story 104 refined successfully! Published at: [wiki_url]"
```

---

## 5. ADK vs. A2A: How They Intersect

*   **ADK (Agent Development Kit):** The **programming model and SDK** you use to build an individual agent. It provides decorators, class wrappers, runtime loops, and local evaluation utilities to ensure your Python code executes as a correct, robust agent.
*   **A2A (Agent-to-Agent):** The **communication protocol and fabric** that connects these agents together. Once you deploy your ADK agents to the Cloud (such as Cloud Run or GKE via `agents-cli deploy`), the A2A protocol enables them to register, discover, and invoke each other across network boundaries, forming a powerful, scalable multi-agent mesh.
