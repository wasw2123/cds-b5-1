import pathlib
import subprocess
import sys

import pytest

from mini_redis import cli
from mini_redis.cli import EXIT_MESSAGE, UNEXPECTED_ERROR, run
from mini_redis.commands import UNKNOWN_COMMAND, WRONG_ARGS, Command
from mini_redis.reply import Reply

PROMPT = "mini-redis> "
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Ctrl+D(EOF)나 Ctrl+C로 끝날 때의 출력: 줄바꿈 한 번 + 종료 문구
END_BY_SIGNAL = "\n" + EXIT_MESSAGE + "\n"


class FakeInput:
    """
    input() 대신 쓴다. 받은 프롬프트를 기록하고, 줄이 다 떨어지면 end 예외를 낸다.
    end 예외를 낸 뒤에 또 불리면 루프가 멈추지 않은 것이므로 AssertionError로 바로 실패시킨다.
    """

    def __init__(self, lines: list[str], end: BaseException) -> None:
        self.lines = list(lines)
        self.end = end
        self.ended = False
        self.prompts: list[str] = []

    def __call__(self, prompt: str = "") -> str:
        if self.ended:
            raise AssertionError("입력이 끝났는데 input()이 다시 불렸습니다 (루프가 멈추지 않음)")
        self.prompts.append(prompt)
        if not self.lines:
            self.ended = True
            raise self.end
        return self.lines.pop(0)


def repl(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    lines: list[str],
    end: BaseException | None = None,
) -> tuple[str, FakeInput]:
    """lines를 차례로 입력한 뒤 end(기본 EOFError)로 끝낸다. (화면 출력, FakeInput)을 돌려준다."""
    fake = FakeInput(lines, end if end is not None else EOFError())
    monkeypatch.setattr("builtins.input", fake)
    run()
    return capsys.readouterr().out, fake


def unknown(name: str) -> str:
    return "(error) " + UNKNOWN_COMMAND.format(command_name=name)


# --- 기본 흐름 -----------------------------------------------------------------


def test_scenario(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    out, fake = repl(monkeypatch, capsys, ['SET a "x y"', "GET a", "HELLO", "GET", "exit", "SET b 1"])
    assert out == (
        "OK\n"
        '"x y"\n'
        + unknown("hello") + "\n"
        + "(error) " + WRONG_ARGS.format(command_name="get", arg_count=1) + "\n"
        + EXIT_MESSAGE + "\n"
    )
    assert fake.prompts == [PROMPT] * 5
    assert fake.lines == ["SET b 1"]


def test_state_persists_between_lines(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, _ = repl(monkeypatch, capsys, ["SET a 1", "SET b 2", "DEL a", "DBSIZE", "GET b", "KEYS"])
    assert out == 'OK\nOK\n(integer) 1\n(integer) 1\n"2"\n1. "b"\n' + END_BY_SIGNAL


def test_each_run_has_its_own_store(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """run()을 다시 부르면 빈 저장소로 시작한다. (모듈 수준 객체를 공유하면 실패)"""
    repl(monkeypatch, capsys, ["SET a 1"])
    out, _ = repl(monkeypatch, capsys, ["GET a", "DBSIZE"])
    assert out == "(nil)\n(integer) 0\n" + END_BY_SIGNAL


# --- 종료 ----------------------------------------------------------------------


@pytest.mark.parametrize("line", ["exit", "quit", "EXIT", "Quit", "  exit  ", '"exit"'])
def test_exit_words(
    line: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, fake = repl(monkeypatch, capsys, [line, "SET a 1"])
    assert out == EXIT_MESSAGE + "\n"
    assert fake.prompts == [PROMPT]
    assert fake.lines == ["SET a 1"]


@pytest.mark.parametrize(("line", "name"), [("exit now", "exit"), ("QUIT 1", "quit"), ("exitx", "exitx")])
def test_exit_with_more_is_unknown_command(
    line: str, name: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, fake = repl(monkeypatch, capsys, [line, "SET a 1"])
    assert out == unknown(name) + "\n" + "OK\n" + END_BY_SIGNAL
    assert fake.prompts == [PROMPT] * 3


def test_eof_right_away(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    out, fake = repl(monkeypatch, capsys, [])
    assert out == END_BY_SIGNAL
    assert fake.prompts == [PROMPT]


def test_ctrl_c(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    out, fake = repl(monkeypatch, capsys, ["SET a 1"], end=KeyboardInterrupt())
    assert out == "OK\n" + END_BY_SIGNAL
    assert fake.prompts == [PROMPT] * 2


# --- 빈 줄과 따옴표 에러 뒤에도 계속 ---------------------------------------------


def test_blank_lines_print_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, fake = repl(monkeypatch, capsys, ["", "   ", "SET a 1", "", "GET a"])
    assert out == 'OK\n"1"\n' + END_BY_SIGNAL
    assert fake.prompts == [PROMPT] * 6


@pytest.mark.parametrize(
    ("bad", "message"),
    [('"abc', "따옴표 짝을 맞춰 작성해주세요."), ('"ab"cd', "닫는 따옴표 뒤에는 공백을 넣어 작성해주세요.")],
)
def test_parser_error_then_continue(
    bad: str, message: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """에러 뒤에 바로 전 줄(DEL a)이 다시 실행되면 '(integer) 0'이 한 줄 더 나온다."""
    out, _ = repl(monkeypatch, capsys, ["SET a 1", "SET b 2", "DEL a", bad, "DBSIZE", "GET b"])
    assert out == "OK\nOK\n(integer) 1\n(error) " + message + '\n(integer) 1\n"2"\n' + END_BY_SIGNAL


# --- 예상하지 못한 예외 ----------------------------------------------------------


def test_unexpected_error_is_hidden_and_loop_continues(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    original = Command.execute

    def broken_execute(self: Command, tokens: list[str]) -> Reply:
        if tokens[0] == "BOOM":
            raise KeyError("secret-internal-detail")
        return original(self, tokens)

    monkeypatch.setattr(Command, "execute", broken_execute)
    out, fake = repl(monkeypatch, capsys, ["SET a 1", "BOOM", "GET a", "BOOM", "DBSIZE"])
    assert out == (
        "OK\n"
        + "(error) " + UNEXPECTED_ERROR + "\n"
        + '"1"\n'
        + "(error) " + UNEXPECTED_ERROR + "\n"
        + "(integer) 1\n"
        + END_BY_SIGNAL
    )
    assert "secret" not in out
    assert "KeyError" not in out
    assert fake.prompts == [PROMPT] * 6


def test_unexpected_error_in_output_step(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """출력 단계(make_msg)에서 난 예외도 같은 구간에서 잡힌다."""

    def broken_make_msg(reply: Reply) -> str:
        raise TypeError("secret-internal-detail")

    monkeypatch.setattr(cli, "make_msg", broken_make_msg)
    out, _ = repl(monkeypatch, capsys, ["SET a 1", "GET a"])
    assert out == ("(error) " + UNEXPECTED_ERROR + "\n") * 2 + END_BY_SIGNAL


# --- python -m mini_redis 로 실제 실행 -------------------------------------------


def run_module(stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603  # 인자가 고정된 목록이고 셸을 쓰지 않음
        [sys.executable, "-X", "utf8", "-m", "mini_redis"],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=ROOT,
        timeout=10,
    )


def test_module_entry_point() -> None:
    result = run_module('SET a "x y"\nGET a\n\n"abc\nexit\nGET a\n')
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == (
        PROMPT + "OK\n"
        + PROMPT + '"x y"\n'
        + PROMPT
        + PROMPT + "(error) 따옴표 짝을 맞춰 작성해주세요.\n"
        + PROMPT + EXIT_MESSAGE + "\n"
    )


def test_module_ends_at_eof() -> None:
    """파이프 입력이 끝나면 멈춘다. 끝없이 돌면 timeout으로 실패한다."""
    result = run_module("SET a 1\n")
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == PROMPT + "OK\n" + PROMPT + END_BY_SIGNAL
