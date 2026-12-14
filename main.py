"""CLI entry point:  python main.py "Write a summary of notes.txt to summary.md" """
from __future__ import annotations

import argparse

from agent.agent import Agent
from agent.approval import ConsoleApprover
from agent.config import Config
from agent.llm import AnthropicClient
from agent.logger import TraceLogger, setup_logging
from agent.tools import build_default_registry


def main() -> None:
    cfg = Config.from_env()
    ap = argparse.ArgumentParser(description="AI task agent with human approval")
    ap.add_argument("task", help="Task for the agent to complete")
    ap.add_argument("--model", default=cfg.model)
    ap.add_argument("--max-steps", type=int, default=cfg.max_steps)
    args = ap.parse_args()

    setup_logging()
    trace = TraceLogger(cfg.log_dir)
    agent = Agent(
        llm=AnthropicClient(args.model, cfg.max_tokens),
        registry=build_default_registry(cfg.workspace),
        approver=ConsoleApprover(),
        trace=trace,
        max_steps=args.max_steps,
    )
    answer = agent.run(args.task)
    print(f"\n--- Result ---\n{answer}\n(trace: {trace.path})")


if __name__ == "__main__":
    main()
