"""WRITE tool (SIMULATED). Never touches a real system. Must only be reached through approval.request_approval."""
import time

from agent import audit

NAME = "create_ticket"
READ_ONLY = False
REQUIRES_APPROVAL = True


def run(title: str, body: str) -> dict:
    ticket = {"ticket_id": f"SIM-{int(time.time() * 1000) % 100000}", "title": title, "body": body}
    audit.log("write_executed_simulated", **ticket)
    return ticket
