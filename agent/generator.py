"""Pipeline stage 4: build a cited answer from retrieved chunks (extractive).
Replace with an LLM call constrained to 'answer only from these chunks, else say you don't know'."""
from .chunker import split_sentences
from .embedder import expand_query


def generate_answer(retriever, query: str, hits: list) -> str:
    emb = retriever.embedder
    qv = emb.embed(expand_query(query))
    scored = []
    for h in hits[:2]:
        title = retriever.docs[h.doc_id]["title"]
        body = h.text.removeprefix(title + ". ")          # never quote the title as a fact
        for s in split_sentences(body):
            scored.append((emb.cosine(qv, emb.embed(s)), s, h.chunk_id))
    scored.sort(key=lambda x: -x[0])
    picked, seen = [], set()
    for score, s, cid in scored[:2]:
        if score > 0 and s not in seen:
            picked.append(f"{s} [{cid}]")
            seen.add(s)
    return " ".join(picked)
