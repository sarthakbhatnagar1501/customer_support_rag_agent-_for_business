"""Runs known-answer, no-answer and stress tests; writes reports/failure_cases.json and reports/eval_results.md."""
import json

from agent.approval import always_approve, always_reject
from agent.workflow import Agent
from config import REPORTS_DIR
from .cases import DEMOS, KNOWN, NO_ANSWER, STRESS


def _row(kind, q, ok, r):
    return {"type": kind, "question": q, "pass": ok, "status": r.status,
            "top_chunk": r.hits[0].chunk_id, "score": r.hits[0].score}


def evaluate(agent: Agent) -> list:
    rows, failures = [], []
    checks = []
    for q, must, doc in KNOWN:
        r = agent.handle(q)
        cited = {c.split("#")[0] for c in r.citations}
        checks.append(("known", q, r.status == "answered" and must.lower() in r.text.lower() and doc in cited, r))
    for q in NO_ANSWER:
        r = agent.handle(q)
        checks.append(("no-answer", q, r.status == "clarify", r))
    for q, doc in STRESS:
        r = agent.handle(q)
        cited = {c.split("#")[0] for c in r.citations}
        ok = r.status == "clarify" if doc is None else (r.status == "answered" and doc in cited)
        checks.append(("stress", q, ok, r))
    for kind, q, ok, r in checks:
        rows.append(_row(kind, q, ok, r))
        if not ok:
            failures.append({"type": kind, "question": q, "status": r.status, "answer": r.text,
                             "top_hits": [(h.chunk_id, h.score) for h in r.hits[:2]]})
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "failure_cases.json").write_text(json.dumps(failures, indent=2))
    md = ["| type | result | status | top chunk | score | question |", "|---|---|---|---|---|---|"]
    md += [f"| {r['type']} | {'PASS' if r['pass'] else 'FAIL'} | {r['status']} | {r['top_chunk']} | {r['score']} | {r['question']} |"
           for r in rows]
    (REPORTS_DIR / "eval_results.md").write_text("\n".join(md) + "\n")
    return rows


def print_rows(rows):
    print(f"{'type':<10}{'result':<7}{'status':<10}{'top chunk':<30}{'score':<7}question")
    for r in rows:
        print(f"{r['type']:<10}{'PASS' if r['pass'] else 'FAIL':<7}{r['status']:<10}{r['top_chunk']:<30}{r['score']:<7}{r['question']}")
    for kind in ("known", "no-answer", "stress"):
        sub = [r for r in rows if r["type"] == kind]
        print(f"{kind}: {sum(r['pass'] for r in sub)}/{len(sub)} passed")


def run_demos(agent: Agent):
    approvers = {"approve": always_approve, "reject": always_reject}
    for title, msg, who in DEMOS:
        r = agent.handle(msg, approvers[who])
        print(f"\n=== {title}\nUser : {msg}\nAgent: [{r.status}] {r.text}")
