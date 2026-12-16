import pytest

from mini_redis.parser import ParserError, parse_int, tokenize

UNCLOSED_QUOTE = "따옴표 짝을 맞춰 작성해주세요."
NO_SPACE_AFTER_QUOTE = "닫는 따옴표 뒤에는 공백을 넣어 작성해주세요."


# --- tokenize: 성공 ------------------------------------------------------------

TOKENIZE_CASES: list[tuple[str, list[str]]] = [
    ("SET a 1", ["SET", "a", "1"]),
    ("  SET   a  1  ", ["SET", "a", "1"]),
    ("", []),
    ("     ", []),
    ('SET a "x y"', ["SET", "a", "x y"]),
    ('SET a "  "', ["SET", "a", "  "]),
    ('SET a ""', ["SET", "a", ""]),
    ('""', [""]),
    ('"" ""', ["", ""]),
    ('"ab" "cd"', ["ab", "cd"]),
    ('"ab"  ', ["ab"]),
    ('SET a "x" b', ["SET", "a", "x", "b"]),
    ('ab"cd"', ["abcd"]),
    ('ab"c d" e', ["abc d", "e"]),
    ("SET name 홍길동", ["SET", "name", "홍길동"]),
    ("it's", ["it's"]),
    ("a\\b", ["a\\b"]),
    ('"a\\"', ["a\\"]),
    # 구분자는 스페이스만이다 (결정). 탭·줄바꿈은 그냥 글자로 토큰에 들어간다.
    ("SET\ta 1", ["SET\ta", "1"]),
    ("a\tb", ["a\tb"]),
    ("\t", ["\t"]),
    ("a\nb", ["a\nb"]),
]


@pytest.mark.parametrize(("line", "expected"), TOKENIZE_CASES)
def test_tokenize(line: str, expected: list[str]) -> None:
    assert tokenize(line) == expected


def test_tokenize_empty_quote_is_a_real_token() -> None:
    """빈 따옴표는 '토큰 없음'이 아니라 빈 문자열 토큰이다. 개수로 구분된다."""
    assert len(tokenize('SET a ""')) == 3
    assert len(tokenize("SET a ")) == 2


# --- tokenize: 실패 ------------------------------------------------------------

TOKENIZE_ERRORS = [
    ('"abc', UNCLOSED_QUOTE),
    ('SET a "x y', UNCLOSED_QUOTE),
    ('"', UNCLOSED_QUOTE),
    ('a"b', UNCLOSED_QUOTE),
    ('"a" "b', UNCLOSED_QUOTE),
    ('"ab"cd', NO_SPACE_AFTER_QUOTE),
    ('""abc', NO_SPACE_AFTER_QUOTE),
    ('a""b', NO_SPACE_AFTER_QUOTE),
    ('"ab""cd"', NO_SPACE_AFTER_QUOTE),
    ('SET a "x"y', NO_SPACE_AFTER_QUOTE),
]


@pytest.mark.parametrize(("line", "message"), TOKENIZE_ERRORS)
def test_tokenize_error(line: str, message: str) -> None:
    with pytest.raises(ParserError) as exc:
        tokenize(line)
    assert str(exc.value) == message


def test_parser_error_is_exception() -> None:
    """cli의 except Exception과 except ParserError가 모두 잡을 수 있어야 한다."""
    assert issubclass(ParserError, Exception)


# --- parse_int: 성공 -----------------------------------------------------------

PARSE_INT_OK = [
    ("0", 0),
    ("7", 7),
    ("30", 30),
    ("100", 100),
    ("-1", -1),
    ("-10", -10),
    ("9223372036854775807", 2**63 - 1),
    ("-9223372036854775808", -(2**63)),
]


@pytest.mark.parametrize(("text", "expected"), PARSE_INT_OK)
def test_parse_int(text: str, expected: int) -> None:
    result = parse_int(text)
    assert type(result) is int
    assert result == expected


# --- parse_int: 실패 -----------------------------------------------------------

PARSE_INT_FAIL = [
    "",
    "-",
    "--1",
    "1-",
    "+5",
    "00",
    "07",
    "007",
    "-0",
    "-07",
    " 12",
    "12 ",
    "1 2",
    "1_000",
    "3.5",
    "1e3",
    "0x10",
    "abc",
    "12a",
    "٣",
    "²",
    "１２",
    "9223372036854775808",
    "-9223372036854775809",
    "99999999999999999999999",
]


@pytest.mark.parametrize("text", PARSE_INT_FAIL)
def test_parse_int_fail(text: str) -> None:
    assert parse_int(text) is None
