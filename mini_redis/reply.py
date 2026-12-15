from dataclasses import dataclass
from enum import Enum


class ReplyType(Enum):
    STATUS = "status"
    BULK = "bulk"
    NIL = "nil"
    INTEGER = "integer"
    ARRAY = "array"
    ERROR = "error"

@dataclass
class Reply:
    kind: ReplyType
    content: str | int | list[str] | None