# Test report and failure log

Pipeline: 10 docs -> sentence-aware chunks -> TF-IDF vectors -> cosine top-3 -> extractive answer with [doc#chunk] citations.
Abstention rule: top score < 0.25 -> clarifying question.

| Suite | Passed |
|---|---|
| Known-answer (5) | 5/5 |
| No-answer (3) | 3/3 |
| Stress probes (9) | 7/9 |
| Unit tests (safety properties) | 9/9 |

Per-question scores: `eval_results.md`. Raw failing outputs: `failure_cases.json`.

## Failure log
| # | Case | What happened | Cause | Status |
|---|---|---|---|---|
| F1 | "What is your refund window?" | Abstained (0.243) though the answer is in the refund doc | Vocabulary mismatch: docs say "30 days", never "window". Synonym expansion raised the score from 0.197, not past 0.25 | OPEN |
| F2 | "How long do refunds take to arrive?" | Abstained (0.197) though doc says 5-7 business days | Same: "arrive" vs "go back to the original payment method" | OPEN |
| F3 | Threshold fragility | "Can I pay with Bitcoin?" (should abstain) scores 0.243, same as F1; "Is shipping free?" (should answer) scores 0.255 | Lowering the threshold to fix F1 would make the Bitcoin question a false positive. A lexical score cannot separate them | OPEN |
| F4 | Title echoed as a fact | Answers began with the document title | Title was included in generation text | FIXED (generator.py strips it) |
| F5 | "Opening hours on Saturday?" | Right chunk cited, but the answer never says "closed on Saturday" | Extractive generation cannot infer | OPEN (needs an LLM generator) |
| F6 | Sentence ordering | Demo 1 leads with "Return shipping is free for defective items" before the 30-day sentence | Sentence ranking by lexical overlap only | OPEN |
| F7 | Chunking barely exercised | 10 docs -> 10 chunks | Sample docs are short | OPEN (add long docs) |

## Next steps
1. Real embeddings or hybrid BM25 + dense retrieval (F1, F2).
2. Calibrate the threshold on 30+ labelled questions; compare score distributions for answerable vs unanswerable (F3).
3. LLM generator restricted to the cited chunks, "I don't know" otherwise (F5, F6).
4. Add 2-3 long documents (F7).
