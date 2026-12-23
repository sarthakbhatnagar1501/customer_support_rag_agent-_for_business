"""Pipeline stage 1: load documents and split them into sentence-aware chunks."""
import re
from dataclasses import dataclass
from pathlib import Path

from config import CHUNK_WORDS


@dataclass
class Chunk:
    id: str      # e.g. "01_refund_policy#1"  (used as the citation)
    doc_id: str
    text: str


def load_docs(docs_dir: Path) -> dict:
    docs = {}
    for p in sorted(docs_dir.glob("*.md")):
        lines = p.read_text().strip().splitlines()
        docs[p.stem] = {"title": lines[0].lstrip("# ").strip(), "text": "\n".join(lines[1:]).strip()}
    return docs


def split_sentences(text: str) -> list:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def chunk_document(doc_id: str, title: str, body: str, target_words: int = CHUNK_WORDS) -> list:
    sents, groups, cur = split_sentences(title + ". " + body), [], []
    for s in sents:
        cur.append(s)
        if sum(len(x.split()) for x in cur) >= target_words:
            groups.append(cur)
            cur = cur[-1:]                      # one-sentence overlap
    if cur and (not groups or cur != groups[-1][-len(cur):]):
        groups.append(cur)
    return [Chunk(f"{doc_id}#{i + 1}", doc_id, " ".join(g)) for i, g in enumerate(groups)]


def chunk_all(docs: dict) -> list:
    return [c for d, v in docs.items() for c in chunk_document(d, v["title"], v["text"])]
