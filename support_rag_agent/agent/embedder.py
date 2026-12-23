"""Pipeline stage 2: embeddings. TF-IDF vectors, pure Python.
Swap this class for a real embedding model (same fit/embed interface) to fix vocabulary-mismatch failures."""
import math
import re
from collections import Counter

STOP = set("""a an the and or of to in on for with is are was were be been it its this that these those do does did
can could i you we my your our me us at by from as if so but not no what which who whom how when where why will would
should have has had there their they them than then also any about into over after before""".split())

SYNONYMS = {"window": "days period", "expires": "valid", "expire": "valid", "price": "cost", "cheap": "cost",
            "parcel": "order", "package": "order", "money": "refund"}


def tokens(text: str) -> list:
    out = []
    for w in re.findall(r"[a-z0-9$@.\-]+", text.lower()):
        w = w.strip(".-")
        if not w or w in STOP:
            continue
        for suf in ("ing", "ed", "es", "s"):
            if len(w) > 4 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        out.append(w)
    return out


def expand_query(query: str) -> str:
    """Cheap query expansion to bridge vocabulary gaps ('refund window' vs '30 days')."""
    extra = [SYNONYMS[w] for w in re.findall(r"[a-z]+", query.lower()) if w in SYNONYMS]
    return query + " " + " ".join(extra)


class TfidfEmbedder:
    def __init__(self):
        self.idf = {}

    def fit(self, texts: list) -> "TfidfEmbedder":
        df = Counter(t for x in texts for t in set(tokens(x)))
        n = len(texts)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1 for t, f in df.items()}
        return self

    def embed(self, text: str) -> dict:
        tf = Counter(tokens(text))
        v = {t: (1 + math.log(f)) * self.idf[t] for t, f in tf.items() if t in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    @staticmethod
    def cosine(a: dict, b: dict) -> float:
        return sum(w * b.get(t, 0.0) for t, w in a.items())
