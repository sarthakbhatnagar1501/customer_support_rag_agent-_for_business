"""Human-in-the-loop: write actions are PROPOSED, shown with exact arguments, and only run if a human approves."""
import json
from typing import Callable

from . import audit

Approver = Callable[[dict], bool]


def cli_approver(action: dict) -> bool:
    print(f"\n  APPROVAL REQUIRED -> {action['tool']}({json.dumps(action['args'])})")
    return input("  Approve? [y/N] ").strip().lower() == "y"


def always_approve(action: dict) -> bool:    # for demos/tests only
    return True


def always_reject(action: dict) -> bool:
    return False


def request_approval(action: dict, approver: Approver) -> bool:
    audit.log("action_proposed", **action)
    decision = bool(approver(action))
    audit.log("approved_by_human" if decision else "rejected_by_human", **action)
    return decision
