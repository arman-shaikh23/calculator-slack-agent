# Architecture

## 1. System Overview

AgentForge is composed of a FastAPI backend and a React/Vite frontend. The architecture adheres to a clean separation of concerns, decoupling the presentation layer, API routing, agent reasoning, and external integrations.

## 2. Agent Flow

1. **User Request**: The user submits a query via the Chat UI.
2. **Memory Layer**: The request is appended to the global agent `Memory`.
3. **Planner**: The `Planner` initializes the ReAct loop, feeding the conversation history into the `LLMService`.
4. **Tool Selection**: The LLM analyzes the prompt and optionally emits a `Action: <tool>` and `Action Input: <input>`.
5. **Execution**: The `Executor` parses the action, matches it against available tools, and runs the tool.
6. **Observation**: The tool returns an observation which is appended to the conversation history, and the loop repeats.
7. **Final Answer**: Once the LLM emits a `Final Answer: <answer>`, the planner returns the response to the user.

## 3. Tool Execution Flow

Tools are encapsulated in static classes implementing a common `execute(input)` signature. The `Executor` dynamically dispatches calls based on the `name` attribute of the tool.

### 4. Search Flow
`SearchTool` -> DuckDuckGo API (via `duckduckgo-search`) -> JSON formatting -> Returns top 5 results.
Gracefully handles rate limiting or empty result sets by returning an explicit "No results" observation.

### 5. Slack Flow
`SlackTool` -> HTTPX POST request to `SLACK_WEBHOOK_URL` -> Validation -> Returns success/error.

### 6. Calculator Flow
`CalculatorTool` -> Preprocessing (percentage/sqrt) -> Validated `eval` with restricted `math` locals -> Returns numeric result.

## 7. Sequence Diagrams

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant FastAPI
    participant Planner
    participant LLM as NVIDIA NIM
    participant Executor
    participant External API

    User->>Frontend: Sends "What is 20% of 500?"
    Frontend->>FastAPI: POST /api/chat/stream
    FastAPI->>Planner: run_stream(message)
    Planner->>LLM: Send history + ReAct Prompt
    LLM-->>Planner: Action: calculator, Input: 20% of 500
    Planner->>Executor: execute_tool(calculator, 20% of 500)
    Executor-->>Planner: Observation: 100
    Planner->>LLM: Send Observation
    LLM-->>Planner: Final Answer: 100
    Planner-->>FastAPI: Stream answer
    FastAPI-->>Frontend: SSE Stream
    Frontend-->>User: Displays "100"
```

## 8. Scaling Strategy

- **Stateless Agent**: The `Planner` is inherently stateless (memory is passed in). It can scale horizontally behind a load balancer.
- **Session Management**: The `global_memory` should be replaced with Redis or PostgreSQL-backed session storage keyed by User ID.
- **Rate Limiting**: Can add standard FastAPI rate limiters to prevent API abuse.

## 9. Security Considerations

- API Keys are exclusively stored in `.env` and injected via Pydantic `BaseSettings`. They are never passed to the frontend.
- Safe evaluation is implemented for the calculator tool (`compile` + restricted locals) to prevent arbitrary code execution via Python's `eval`.
- The application implements CORS restrictions (configurable in `main.py`).
