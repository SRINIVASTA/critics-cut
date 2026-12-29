from enum import Enum


class WatchStatus(str, Enum):
    WANT_TO_WATCH = "want_to_watch"
    WATCHING = "watching"
    COMPLETED = "completed"


class GuardrailDecision(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    REDACT = "redact"
