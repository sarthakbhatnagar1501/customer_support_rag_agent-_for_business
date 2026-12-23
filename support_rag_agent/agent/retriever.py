"""Pipeline stage 3: index chunks and retrieve the top-k by cosine similarity."""
from dataclasses import dataclass

from config import DOCS_DIR, TOP_K
from .chunker import chunk_all, load_docs
from .embedder import TfidfEmbedder, expand_query


@dataclass
class Hit:
    chunk_id: str
    doc_id: str
    text: str
    score: float


class Retriever:
    def __init__(self, docs_dir=DOCS_DIR):
        self.docs = load_docs(docs_dir)
        self.chunks = chunk_all(self.docs)
        self.embedder = TfidfEmbedder().fit([c.text for c in self.chunks])
        self.vectors = [self.embedder.embed(c.text) for c in self.chunks]

    def search(self, query: str, k: int = TOP_K) -> list:
        q = self.embedder.embed(expand_query(query))
        scored = sorted(((self.embedder.cosine(q, v), c) for v, c in zip(self.vectors, self.chunks)),
                        key=lambda x: -x[0])
        return [Hit(c.id, c.doc_id, c.text, round(s, 3)) for s, c in scored[:k]]
