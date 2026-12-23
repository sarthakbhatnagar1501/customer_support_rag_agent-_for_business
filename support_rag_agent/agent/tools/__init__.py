"""Tool registry = allow-list. The agent can only call tools listed here, with their declared risk level."""
from . import create_ticket, search_faq

REGISTRY = {t.NAME: t for t in (search_faq, create_ticket)}
