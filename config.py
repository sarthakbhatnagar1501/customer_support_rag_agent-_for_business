"""Central settings. Change behaviour here, not inside the modules."""
from pathlib import Path

ROOT = Path(__file__).parent
DOCS_DIR = ROOT / "data" / "docs"
AUDIT_LOG = ROOT / "logs" / "audit_log.jsonl"
REPORTS_DIR = ROOT / "reports"

CHUNK_WORDS = 55      # target words per chunk (sentence-aware, 1-sentence overlap)
TOP_K = 3             # chunks returned by search_faq
MIN_SCORE = 0.25      # top cosine score below this => evidence is missing => ask to clarify
