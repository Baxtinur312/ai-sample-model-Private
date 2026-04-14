"""CLI entry point for the computer-use agent."""

from __future__ import annotations

import argparse
import os

from .agent import ComputerUseAgent
from .config import AgentConfig, get_api_key


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Computer-use AI agent")
    parser.add_argument("task", nargs="*", help="Task to execute")
    parser.add_argument("--provider", default=None, choices=["openai", "google"], help="LLM provider")
    parser.add_argument("--model", default=None, help="Model name override")
    parser.add_argument("--max-steps", type=int, default=None, help="Maximum number of loop steps")
    parser.add_argument("--unsafe", action="store_true", help="Disable safe mode confirmations")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = AgentConfig.from_env()

    if args.provider:
        config.provider = args.provider
    if args.model:
        config.model = args.model
    if args.max_steps:
        config.max_steps = args.max_steps
    if args.unsafe:
        config.safe_mode = False

    api_key = get_api_key(config.provider)
    if not api_key:
        env_name = "OPENAI_API_KEY" if config.provider == "openai" else "GOOGLE_API_KEY"
        raise SystemExit(f"Missing API key. Set {env_name}.")

    if config.provider in {"google", "gemini"}:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
    else:
        os.environ.setdefault("OPENAI_API_KEY", api_key)

    if args.task:
        goal = " ".join(args.task)
        ComputerUseAgent(config).run(goal)
        return

    print("Interactive mode. Enter blank line to quit.")
    while True:
        goal = input("Task> ").strip()
        if not goal:
            print("Bye.")
            return
        ComputerUseAgent(config).run(goal)


if __name__ == "__main__":
    main()
