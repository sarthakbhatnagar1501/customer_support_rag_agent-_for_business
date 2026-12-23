#!/usr/bin/env python3
"""CLI entry point.
  python main.py eval     known-answer + no-answer + stress tests, writes reports/
  python main.py demo     the workflow scenarios (answer, clarify, approved action, rejected actions)
  python main.py chat     interactive; YOU approve or reject write actions
"""
import sys

from agent.approval import cli_approver
from agent.workflow import Agent
from evals.run_eval import evaluate, print_rows, run_demos


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "eval"
    agent = Agent()
    print(f"Indexed {len(agent.retriever.docs)} documents -> {len(agent.retriever.chunks)} chunks\n")
    if cmd == "eval":
        print_rows(evaluate(agent))
    elif cmd == "demo":
        run_demos(agent)
    elif cmd == "chat":
        while (msg := input("\nYou: ").strip()):
            r = agent.handle(msg, cli_approver)
            print(f"Agent: [{r.status}] {r.text}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
