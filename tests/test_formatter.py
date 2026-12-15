import pytest

from mini_redis.formatter import formatter
from mini_redis.reply import Reply, ReplyType


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        (Reply(ReplyType.STATUS, "OK"), "OK"),
        (Reply(ReplyType.BULK, "Alice"), '"Alice"'),
        (Reply(ReplyType.BULK, "OK"), '"OK"'),
        (Reply(ReplyType.BULK, ""), '""'),
        (Reply(ReplyType.BULK, "홍길동"), '"홍길동"'),
        (Reply(ReplyType.BULK, "a b"), '"a b"'),
        (Reply(ReplyType.NIL, None), "(nil)"),
        (Reply(ReplyType.INTEGER, 0), "(integer) 0"),
        (Reply(ReplyType.INTEGER, 1), "(integer) 1"),
        (Reply(ReplyType.INTEGER, 12345), "(integer) 12345"),
        (Reply(ReplyType.ARRAY, []), "(empty array)"),
        (Reply(ReplyType.ARRAY, ["user:2"]), '1. "user:2"'),
        (Reply(ReplyType.ERROR, "잘못된 명령입니다."), "(error) 잘못된 명령입니다."),
    ],
)
def test_each_kind(reply: Reply, expected: str) -> None:
    assert formatter(reply) == expected


def test_status_ok_and_bulk_ok_are_different() -> None:
    """같은 글자 OK라도 상태 응답은 따옴표 없이, 값 응답은 따옴표와 함께 나온다"""
    status = formatter(Reply(ReplyType.STATUS, "OK"))
    bulk = formatter(Reply(ReplyType.BULK, "OK"))
    assert status == "OK"
    assert bulk == '"OK"'
    assert status != bulk


def test_bulk_nil_string_is_not_nil() -> None:
    """사용자가 저장한 문자열 (nil)과 키 없음 (nil)은 다르게 나온다"""
    assert formatter(Reply(ReplyType.BULK, "(nil)")) == '"(nil)"'
    assert formatter(Reply(ReplyType.NIL, None)) == "(nil)"


def test_array_numbering_and_lines() -> None:
    result = formatter(Reply(ReplyType.ARRAY, ["user:2", "user:3", "a b"]))
    assert result == '1. "user:2"\n2. "user:3"\n3. "a b"'
    lines = result.split("\n")
    assert len(lines) == 3
    assert not result.endswith("\n")
    assert not result.startswith("\n")


def test_array_keeps_given_order() -> None:
    assert formatter(Reply(ReplyType.ARRAY, ["b", "a"])) == '1. "b"\n2. "a"'


@pytest.mark.parametrize("content", ["abc", 3, None])
def test_array_with_non_list_content_raises(content: str | int | None) -> None:
    """ARRAY에 list가 아닌 것이 들어오면 (error)로 조용히 넘어가지 않고 예외가 난다"""
    with pytest.raises(TypeError, match="ARRAY 응답의 내용은 list여야 합니다"):
        formatter(Reply(ReplyType.ARRAY, content))


SAMPLES: list[tuple[ReplyType, str | int | list[str] | None, str]] = [
    (ReplyType.STATUS, "OK", "OK"),
    (ReplyType.BULK, "v", '"v"'),
    (ReplyType.NIL, None, "(nil)"),
    (ReplyType.INTEGER, 1, "(integer) 1"),
    (ReplyType.ARRAY, ["k"], '1. "k"'),
    (ReplyType.ERROR, "e", "(error) e"),
]


def test_samples_cover_every_kind() -> None:
    """아래 테스트가 ReplyType의 모든 종류를 빠짐없이 다루는지 확인한다 (종류가 늘면 여기서 실패)"""
    assert sorted(kind.name for kind, _, _ in SAMPLES) == sorted(kind.name for kind in ReplyType)


@pytest.mark.parametrize(("kind", "content", "expected"), SAMPLES)
def test_every_kind_exact_output(kind: ReplyType, content: str | int | list[str] | None, expected: str) -> None:
    assert formatter(Reply(kind, content)) == expected
