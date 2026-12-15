from mini_redis.reply import Reply, ReplyType


def formatter(reply: Reply) -> str:
    """
    응답 객체를 받아 화면에 출력할 문자열을 반환합니다.
    STATUS는 OK, BULK는 "밸류", NIL은 (nil), INTEGER는 (integer) N,
    ARRAY는 1. "키" 형식의 여러 줄(비어 있으면 (empty array)), ERROR는 (error) 문구입니다.
    ARRAY의 내용이 list가 아니면 TypeError를 발생시킵니다.
    """
    if reply.kind == ReplyType.STATUS:
        return "OK"

    if reply.kind == ReplyType.BULK:
        return f'"{reply.content}"'

    if reply.kind == ReplyType.NIL:
        return "(nil)"

    if reply.kind == ReplyType.INTEGER:
        return f"(integer) {reply.content}"

    if reply.kind == ReplyType.ARRAY:
        if not isinstance(reply.content, list):
            raise TypeError(f"ARRAY 응답의 내용은 list여야 합니다: {reply.content!r}")
        if not reply.content:
            return "(empty array)"
    
        lines = [f'{i}. "{word}"' for i, word in enumerate(reply.content, start=1)]
        return "\n".join(lines)

    return f"(error) {reply.content}"
