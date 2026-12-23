"""Step 1: turn raw text into a structured UserRequest. Input is untrusted."""
import re
from dataclasses import dataclass

_WANTS_TICKET = re.compile(r"\b(raise|open|create|submit|file)\b.*\b(ticket|request)\b", re.I)


@dataclass(frozen=True)
class UserRequest:
    text: str
    wants_action: bool   # does the user ask for a write action (ticket)?

    @classmethod
    def parse(cls, text: str) -> "UserRequest":
        text = text.strip()
        return cls(text=text, wants_action=bool(_WANTS_TICKET.search(text)))
