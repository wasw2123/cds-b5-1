import pytest

from mini_redis.commands import (
    EMPTY_COMMAND,
    OOM,
    UNKNOWN_COMMAND,
    WRONG_ARGS,
    Command,
)
from mini_redis.formatter import formatter
from mini_redis.reply import Reply, ReplyType


def ok() -> Reply:
    return Reply(ReplyType.STATUS, "OK")


def unknown(name: str) -> Reply:
    return Reply(ReplyType.ERROR, UNKNOWN_COMMAND.format(command_name=name))


def wrong_args(name: str, count: int) -> Reply:
    return Reply(ReplyType.ERROR, WRONG_ARGS.format(command_name=name, arg_count=count))


def assert_int_reply(reply: Reply, n: int) -> None:
    """INTEGER 응답의 내용이 bool이 아니라 진짜 int인지까지 확인한다 (True == 1이라 == 비교만으로는 못 잡음)"""
    assert reply.kind == ReplyType.INTEGER
    assert type(reply.content) is int
    assert reply.content == n


@pytest.fixture
def cmd() -> Command:
    return Command()


# --- 명령별 정상 동작 ---------------------------------------------------------


def test_set_and_get(cmd: Command) -> None:
    assert cmd.execute(["SET", "a", "1"]) == ok()
    assert cmd.execute(["GET", "a"]) == Reply(ReplyType.BULK, "1")
    assert cmd.store.get("a") == "1"


def test_get_missing_is_nil(cmd: Command) -> None:
    assert cmd.execute(["GET", "nope"]) == Reply(ReplyType.NIL, None)


def test_get_empty_string_value_is_bulk_not_nil(cmd: Command) -> None:
    cmd.execute(["SET", "e", ""])
    assert cmd.execute(["GET", "e"]) == Reply(ReplyType.BULK, "")


def test_overwrite(cmd: Command) -> None:
    cmd.execute(["SET", "a", "1"])
    assert cmd.execute(["SET", "a", "2"]) == ok()
    assert cmd.execute(["GET", "a"]) == Reply(ReplyType.BULK, "2")
    assert_int_reply(cmd.execute(["DBSIZE"]), 1)


def test_del_twice(cmd: Command) -> None:
    cmd.execute(["SET", "a", "1"])
    assert_int_reply(cmd.execute(["DEL", "a"]), 1)
    assert_int_reply(cmd.execute(["DEL", "a"]), 0)
    assert cmd.store.dbsize() == 0


def test_exists(cmd: Command) -> None:
    assert_int_reply(cmd.execute(["EXISTS", "a"]), 0)
    cmd.execute(["SET", "a", "1"])
    assert_int_reply(cmd.execute(["EXISTS", "a"]), 1)
    cmd.execute(["DEL", "a"])
    assert_int_reply(cmd.execute(["EXISTS", "a"]), 0)


def test_dbsize_follows_set_and_del(cmd: Command) -> None:
    assert_int_reply(cmd.execute(["DBSIZE"]), 0)
    cmd.execute(["SET", "a", "1"])
    cmd.execute(["SET", "b", "2"])
    assert_int_reply(cmd.execute(["DBSIZE"]), 2)
    cmd.execute(["DEL", "a"])
    assert_int_reply(cmd.execute(["DBSIZE"]), 1)


def test_keys(cmd: Command) -> None:
    assert cmd.execute(["KEYS"]) == Reply(ReplyType.ARRAY, [])
    for key in ["user:1", "user:2", "user:3"]:
        cmd.execute(["SET", key, "v"])
    reply = cmd.execute(["KEYS"])
    assert reply.kind == ReplyType.ARRAY
    assert isinstance(reply.content, list)
    assert sorted(reply.content) == ["user:1", "user:2", "user:3"]


def test_set_failure_is_oom_error(cmd: Command, monkeypatch: pytest.MonkeyPatch) -> None:
    """store.set이 실패(False)하면 STATUS가 아니라 ERROR OOM이 나온다 (Step 5에서 실제로 쓰이는 경로)"""
    monkeypatch.setattr(cmd.store, "set", lambda key, value: False)
    assert cmd.execute(["SET", "a", "1"]) == Reply(ReplyType.ERROR, OOM)


# --- 명령 이름과 키의 대소문자 ---------------------------------------------------


@pytest.mark.parametrize("name", ["set", "SET", "Set", "sEt"])
def test_command_name_is_case_insensitive(cmd: Command, name: str) -> None:
    assert cmd.execute([name, "a", "1"]) == ok()
    assert cmd.store.get("a") == "1"


def test_every_command_accepts_lowercase(cmd: Command) -> None:
    """SET뿐 아니라 6개 명령 모두 소문자 이름으로 동작한다"""
    assert cmd.execute(["set", "a", "1"]) == ok()
    assert cmd.execute(["get", "a"]) == Reply(ReplyType.BULK, "1")
    assert_int_reply(cmd.execute(["exists", "a"]), 1)
    assert_int_reply(cmd.execute(["dbsize"]), 1)
    assert cmd.execute(["keys"]) == Reply(ReplyType.ARRAY, ["a"])
    assert_int_reply(cmd.execute(["del", "a"]), 1)
    assert cmd.store.dbsize() == 0


def test_key_and_value_keep_case(cmd: Command) -> None:
    cmd.execute(["SET", "Name", "Alice"])
    assert cmd.execute(["GET", "Name"]) == Reply(ReplyType.BULK, "Alice")
    assert cmd.execute(["GET", "name"]) == Reply(ReplyType.NIL, None)
    assert cmd.execute(["GET", "NAME"]) == Reply(ReplyType.NIL, None)


# --- 에러: 빈 입력, 없는 명령, 인자 개수 ---------------------------------------


def test_empty_tokens(cmd: Command) -> None:
    assert cmd.execute([]) == Reply(ReplyType.ERROR, EMPTY_COMMAND)


@pytest.mark.parametrize(
    ("tokens", "shown_name"),
    [(["FOO"], "foo"), (["foo", "a"], "foo"), (["HeLLo", "a", "b", "c"], "hello")],
)
def test_unknown_command(cmd: Command, tokens: list[str], shown_name: str) -> None:
    """에러 문구에는 소문자로 바꾼 이름이 들어간다 (기대값은 코드와 같은 변환으로 계산하지 않고 직접 적음)"""
    assert cmd.execute(tokens) == unknown(shown_name)
    assert cmd.store.dbsize() == 0


@pytest.mark.parametrize(
    ("name", "shown_name"),
    [
        ("execute", "execute"),
        ("STORE", "store"),
        ("commands", "commands"),
        ("_get_item", "_get_item"),
        ("__init__", "__init__"),
        ("DELETE", "delete"),
        ("hm", "hm"),
    ],
)
def test_internal_names_are_not_commands(cmd: Command, name: str, shown_name: str) -> None:
    """메서드·속성 이름을 입력해도 명령 표에 없으면 unknown이다 (사용자 입력으로 내부를 호출하지 못함)"""
    cmd.execute(["SET", "a", "1"])
    assert cmd.execute([name, "a"]) == unknown(shown_name)
    assert cmd.execute([name]) == unknown(shown_name)
    assert cmd.store.get("a") == "1"


@pytest.mark.parametrize(
    ("tokens", "name", "count"),
    [
        (["SET"], "set", 2),
        (["SET", "a"], "set", 2),
        (["SET", "a", "1", "x"], "set", 2),
        (["GET"], "get", 1),
        (["GET", "a", "b"], "get", 1),
        (["DEL"], "del", 1),
        (["DEL", "a", "b"], "del", 1),
        (["EXISTS"], "exists", 1),
        (["EXISTS", "a", "b"], "exists", 1),
        (["DBSIZE", "x"], "dbsize", 0),
        (["KEYS", "*"], "keys", 0),
    ],
)
def test_wrong_number_of_arguments(cmd: Command, tokens: list[str], name: str, count: int) -> None:
    cmd.execute(["SET", "a", "1"])
    assert cmd.execute(tokens) == wrong_args(name, count)
    assert cmd.store.dbsize() == 1
    assert cmd.store.get("a") == "1"


def test_wrong_args_does_not_store_or_delete(cmd: Command) -> None:
    """인자 개수 오류면 store를 부르지 않는다: SET은 저장하지 않고, DEL은 지우지 않는다"""
    cmd.execute(["SET", "keep", "1"])
    cmd.execute(["SET", "only_key"])
    cmd.execute(["SET", "x", "1", "extra"])
    cmd.execute(["DEL", "keep", "extra"])
    assert sorted(cmd.store.keys()) == ["keep"]


def test_commands_have_separate_stores() -> None:
    first = Command()
    second = Command()
    first.execute(["SET", "a", "1"])
    assert second.execute(["GET", "a"]) == Reply(ReplyType.NIL, None)


# --- 화면 출력까지 (commands + formatter) --------------------------------------


def run(cmd: Command, *tokens: str) -> str:
    return formatter(cmd.execute(list(tokens)))


def test_screen_output_scenario(cmd: Command) -> None:
    assert run(cmd, "SET", "a", "1") == "OK"
    assert run(cmd, "GET", "a") == '"1"'
    assert run(cmd, "GET", "nope") == "(nil)"
    assert run(cmd, "SET", "a", "2") == "OK"
    assert run(cmd, "GET", "a") == '"2"'
    assert run(cmd, "DBSIZE") == "(integer) 1"
    assert run(cmd, "DEL", "a") == "(integer) 1"
    assert run(cmd, "DEL", "a") == "(integer) 0"
    assert run(cmd, "EXISTS", "a") == "(integer) 0"
    assert run(cmd, "DBSIZE") == "(integer) 0"
    assert run(cmd, "KEYS") == "(empty array)"


def test_screen_ok_value_has_quotes(cmd: Command) -> None:
    assert run(cmd, "SET", "k", "OK") == "OK"
    assert run(cmd, "GET", "k") == '"OK"'


def test_screen_korean_value(cmd: Command) -> None:
    run(cmd, "SET", "name", "홍길동")
    assert run(cmd, "GET", "name") == '"홍길동"'


def test_screen_keys_three(cmd: Command) -> None:
    for key in ["user:1", "user:2", "user:3"]:
        run(cmd, "SET", key, "v")
    lines = run(cmd, "KEYS").split("\n")
    assert len(lines) == 3
    numbers = [line.split(". ", 1)[0] for line in lines]
    keys = sorted(line.split(". ", 1)[1] for line in lines)
    assert numbers == ["1", "2", "3"]
    assert keys == ['"user:1"', '"user:2"', '"user:3"']


def test_screen_errors(cmd: Command) -> None:
    assert run(cmd, "FOO") == f"(error) {UNKNOWN_COMMAND.format(command_name='foo')}"
    assert run(cmd, "GET") == f"(error) {WRONG_ARGS.format(command_name='get', arg_count=1)}"
    assert run(cmd) == f"(error) {EMPTY_COMMAND}"
