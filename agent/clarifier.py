"""Workflow step: when evidence is missing, ask instead of guessing."""


def ask_clarification(retriever, hits: list) -> str:
    topics = sorted({retriever.docs[h.doc_id]["title"] for h in hits[:2]})
    return ("I couldn't find that in the knowledge base. Could you rephrase, or tell me which topic it "
            f"relates to (closest: {', '.join(topics)})?")
