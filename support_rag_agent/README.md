# Support RAG agent

A retrieval-based assistant with a **read-only tool**, **clarification when evidence is missing**, and **human approval before a simulated write**. Pure Python 3.9+, no dependencies.

## Workflow

```
user request -> policy gate -> search_faq (read-only) -> evidence >= MIN_SCORE?
                    |                                      |-- no  -> ask clarifying question
                    |                                      '-- yes -> cited answer
                    '-- unsafe -> refuse + log                         |
                                                    user asked for action? -> propose -> HUMAN APPROVAL
                                                                                      |-- approve -> create_ticket (simulated) + audit
                                                                                      '-- reject  -> cancel + audit
```

## Project layout

```
support_rag_agent/
├── main.py                  CLI: eval | demo | chat
├── config.py                chunk size, TOP_K, MIN_SCORE, paths
├── agent/
│   ├── user_request.py      step 1  parse untrusted input, detect action intent
│   ├── policy_gate.py       step 2  block unsafe intent BEFORE any tool runs
│   ├── chunker.py           RAG 1   load docs, sentence-aware chunks (+1 sentence overlap)
│   ├── embedder.py          RAG 2   TF-IDF vectors, query expansion  (swap for a real model)
│   ├── retriever.py         RAG 3   index + cosine top-k
│   ├── generator.py         RAG 4   cited extractive answer          (swap for an LLM)
│   ├── clarifier.py         ask instead of guessing when evidence is weak
│   ├── approval.py          human-in-the-loop gate for write actions
│   ├── audit.py             append-only JSONL audit trail
│   ├── workflow.py          orchestrator tying the steps together
│   └── tools/
│       ├── __init__.py      tool registry = allow-list
│       ├── search_faq.py    READ-ONLY tool
│       └── create_ticket.py WRITE tool (simulated, requires approval)
├── data/docs/               10 sample knowledge-base documents
├── evals/
│   ├── cases.py             5 known-answer, 3 no-answer, 9 stress questions, 5 demo scenarios
│   └── run_eval.py          runner; writes reports/
├── tests/test_workflow.py   9 unit tests for the safety properties
├── reports/                 REPORT.md (analysis), eval_results.md, failure_cases.json
└── logs/audit_log.jsonl     sample audit trail from a demo run
```

## Run

```bash
python main.py eval      # tests + writes reports/
python main.py demo      # 5 scenarios incl. policy-gate refusal and human rejection
python main.py chat      # interactive; you approve/reject writes
python -m unittest discover -s tests -t .
```

## Safety properties (each covered by a test)

- Unsafe requests are refused by the policy gate before `search_faq` is ever called.
- The write tool can only be reached through `approval.request_approval`; a rejection never writes.
- Order in the audit log is always proposed -> approved -> written.
- Plain questions never propose an action.
- Missing evidence produces a question, not an invented answer.

## Where to improve

See `reports/REPORT.md`: better embeddings, threshold calibration, an LLM generator limited to cited chunks, and longer documents.
