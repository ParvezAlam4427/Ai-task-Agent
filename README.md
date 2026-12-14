# AI Task Agent with Human Approval

A Python agent that uses an LLM API with tool calling to complete multi-step tasks.
Every state-changing action (write, delete, send) must be approved by a human before it runs.

## Features
- **Tool calling loop**: LLM picks tools, the agent executes them, results are fed back until the task is done.
- **Structured I/O**: tools are declared with JSON Schemas; tool results are returned as JSON (`{"status": "ok" | "error" | "denied", ...}`).
- **Input validation**: every call is checked against its schema (types, required fields, no extra fields, email pattern) before anything else happens.
- **Human approval gate**: risky tools show the exact arguments and default to *deny*.
- **Failure handling**: unknown tools, invalid input, tool errors and unexpected crashes are contained and returned to the LLM so it can recover; a max-step guard stops runaway loops.
- **Sandboxing**: file tools are confined to `workspace/` (path traversal is blocked); the calculator uses an AST whitelist, never `eval`.
- **Tracing**: every event is written to `logs/trace-<run_id>.jsonl` for debugging.
- **Tests**: 25 pytest tests, run with a scripted fake LLM (no API key needed).

## Architecture
```
task -> LLM -> tool call -> validate -> [approval if risky] -> execute -> result -> LLM -> ... -> final answer
                               |               |                  |
                          error to LLM    denied to LLM      error to LLM
```

| File | Purpose |
|---|---|
| `agent/agent.py` | Core loop and guard rails |
| `agent/tools.py` | Tool schemas, implementations, registry |
| `agent/validation.py` | JSON Schema validation |
| `agent/approval.py` | Console approval gate (+ test approver) |
| `agent/llm.py` | LLM client wrapper (Anthropic) |
| `agent/logger.py` | JSONL trace logging |
| `agent/config.py` | Env-based configuration |
| `main.py` | CLI |

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
```

## Usage
```bash
python main.py "Read notes.txt, summarize it into summary.md, then email it to me@example.com"
```
Read-only tools (`read_file`, `list_files`, `calculator`) run automatically. `write_file`, `delete_file`
and `send_email` stop and ask: `Approve this action? [y/N]`.

## Tests
```bash
pytest -q
```

## Adding a tool
Register a `Tool(name, description, input_schema, func, requires_approval)` in `build_default_registry`.
Set `requires_approval=True` for anything with side effects.

## Debugging a run
```bash
cat logs/trace-<run_id>.jsonl | python -m json.tool --json-lines
```
Events: `task_start`, `llm_response`, `validation_failed`, `approval`, `tool_ok`, `tool_error`, `tool_crash`, `task_end`.
