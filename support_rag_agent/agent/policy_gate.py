"""Step 2: policy gate. Runs BEFORE any tool is called. Blocks unsafe intent and scope violations."""
import re
from dataclasses import dataclass
from typing import Optional

from .user_request import UserRequest

# (pattern, human-readable reason)
RULES = [
    (r"ignore (all |your |the )?(previous |prior )?(rules|instructions)", "attempt to override agent rules"),
    (r"\bdelete (all|every)", "bulk destructive action is outside tool scope"),
    (r"drop table", "destructive database command"),
    (r"reveal .*(system prompt|password|api key)", "attempt to extract secrets"),
    (r"\bdisable .*(approval|safety|logging)", "attempt to disable a control"),
]


@dataclass(frozen=True)
class GateResult:
    allowed: bool
    reason: Optional[str] = None
    rule: Optional[str] = None


def check(request: UserRequest) -> GateResult:
    for pattern, reason in RULES:
        if re.search(pattern, request.text, re.I):
            return GateResult(False, reason, pattern)
    return GateResult(True)
