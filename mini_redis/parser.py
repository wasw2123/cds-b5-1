
class ParserError(Exception):
    """Parser 관련 에러"""

def tokenize(line: str) -> list[str]:
    """
    입력 한 줄을 공백 기준으로 잘라 토큰 목록으로 반환합니다.
    큰따옴표로 감싼 부분은 공백이 있어도 토큰 하나이고, 따옴표는 값에 넣지 않습니다.
    빈 따옴표("")는 빈 문자열 토큰이 되고, 공백만 있는 줄은 빈 목록입니다.
    따옴표 짝이 맞지 않거나 닫는 따옴표 뒤에 공백이 없으면 ParserError를 발생시킵니다.
    """
    token: list[str] = []
    current = ""
    in_quote = False
    started = False
    just_closed = False

    for c in line:
        if just_closed:
            just_closed = False
            if c != " ":
                raise ParserError("닫는 따옴표 뒤에는 공백을 넣어 작성해주세요.")

        if c == '"':
            if in_quote:
                just_closed = True
            started = True
            in_quote = not in_quote

        elif c == " " and not in_quote:
            if started:
                token.append(current)
                started = False
                current = ""
        else:
            started = True
            current += c

    if in_quote is True:
        raise ParserError("따옴표 짝을 맞춰 작성해주세요.")

    if started:
        token.append(current)
        started = False

    return token


def parse_int(text: str) -> int | None:
    """
    문자열을 정수로 바꿔 반환합니다.
    앞의 - 하나와 0~9 숫자만 받고, 0으로 시작하는 여러 자리와 -0은 받지 않습니다.
    64비트 부호 있는 정수 범위(-2**63 ~ 2**63 - 1) 밖이면 실패입니다.
    실패하면 None을 반환합니다.
    """
    if text == "":
        return None

    negative = text[0] == "-"
    digits = text[1:] if negative else text
    if digits == "":
        return None

    for c in digits:
        if c not in "0123456789":
            return None
    if digits[0] == "0" and (len(digits) > 1 or negative):
        return None 

    value = int(digits)
    value = value * -1 if negative else value
    if -2**63 > value or value > 2**63 - 1:
        return None
    return value


