from dataclasses import dataclass
from enum import Enum


class ReplyType(Enum):
    """
    응답 종류
    STATUS는 OK, BULK는 "값", NIL은 (nil), INTEGER는 (integer) N,
    ARRAY는 1. "키" 목록, ERROR는 (error) 문구로 출력합니다.
    """
    STATUS = "status"
    BULK = "bulk"
    NIL = "nil"
    INTEGER = "integer"
    ARRAY = "array"
    ERROR = "error"

@dataclass
class Reply:
    """
    명령 실행 결과를 종류와 내용으로 가지는 응답 객체
    commands에서 만들고 formatter에서 문자열로 바꿉니다.
    값 변환은 하지 않고 받은 그대로 가지고 있습니다.
    """
    kind: ReplyType
    content: str | int | list[str] | None