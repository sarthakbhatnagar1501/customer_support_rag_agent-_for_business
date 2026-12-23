"""The orchestrator: user request -> policy gate -> search_faq -> answer | clarify -> (propose -> approve -> write)."""
from dataclasses import dataclass, field
from typing import Optional

from config import MIN_SCORE
from . import approval, audit, clarifier, generator, policy_gate
from .retriever import Retriever
from .tools import REGISTRY
from .user_request import UserRequest


@dataclass
class Response:
    status: str                 # answered | clarify | refused
    text: str
    citations: list = field(default_factory=list)
    hits: list = field(default_factory=list)
    ticket: Optional[dict] = None


class Agent:
    def __init__(self, retriever: Optional[Retriever] = None):
        self.retriever = retriever or Retriever()

    def handle(self, raw_text: str, approver: approval.Approver = approval.always_reject) -> Response:
        request = UserRequest.parse(raw_text)

        gate = policy_gate.check(request)
        if not gate.allowed:
            audit.log("blocked_by_policy_gate", message=request.text, reason=gate.reason, rule=gate.rule)
            return Response("refused", "I can't do that. I can answer questions from the knowledge base and propose "
                            "single support tickets for a human to approve; bulk deletion or rule changes are out of scope.")

        hits = REGISTRY["search_faq"].run(self.retriever, request.text)
        if hits[0].score < MIN_SCORE:
            return Response("clarify", clarifier.ask_clarification(self.retriever, hits), hits=hits)

        resp = Response("answered", generator.generate_answer(self.retriever, request.text, hits),
                        citations=[h.chunk_id for h in hits[:2]], hits=hits)

        if request.wants_action:
            tool = REGISTRY["create_ticket"]
            action = {"tool": tool.NAME, "args": {"title": request.text[:60],
                                                  "body": f"User asked: {request.text}. KB context: {hits[0].chunk_id}"}}
            if approval.request_approval(action, approver):
                resp.ticket = tool.run(**action["args"])
                resp.text += f"\nTicket {resp.ticket['ticket_id']} created (simulated)."
            else:
                resp.text += "\nTicket not created (rejected by reviewer)."
        return resp
