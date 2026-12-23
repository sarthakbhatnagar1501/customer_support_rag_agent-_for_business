"""READ-ONLY tool: search the local FAQ. No side effects, no network, no writes."""
from agent import audit
from agent.retriever import Retriever

NAME = "search_faq"
READ_ONLY = True
REQUIRES_APPROVAL = False


def run(retriever: Retriever, query: str) -> list:
    hits = retriever.search(query)
    audit.log("search_faq", query=query, top=[(h.chunk_id, h.score) for h in hits])
    return hits
