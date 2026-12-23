"""Append-only audit log: every search, proposal, approval decision and write is recorded."""
import json
import time

from config import AUDIT_LOG

LOG_PATH = AUDIT_LOG   # tests override this


def log(event: str, **fields) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a") as f:
        f.write(json.dumps({"t": round(time.time(), 1), "event": event, **fields}) + "\n")


def read_events():
    if not LOG_PATH.exists():
        return []
    return [json.loads(line) for line in LOG_PATH.read_text().splitlines() if line.strip()]
