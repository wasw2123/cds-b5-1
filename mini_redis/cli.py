
from mini_redis.commands import Command
from mini_redis.formatter import make_msg
from mini_redis.parser import ParserError, tokenize

EXIT_MESSAGE = "mini-redis를 종료합니다."
UNEXPECTED_ERROR = "예상하지 못한 오류가 발생했습니다. 다시 입력해주세요."


def run() -> None:
    """
    mini-redis> 프롬프트로 한 줄씩 입력받아 실행하고 결과를 출력하는 일을 반복합니다.
    입력을 토큰으로 자르고, 빈 줄이면 아무것도 출력하지 않고 다음 입력을 받습니다.
    exit 또는 quit 하나만 입력하면(대소문자 무시) 종료 문구를 출력하고 끝납니다.
    Ctrl+D(입력 끝)와 Ctrl+C는 줄을 바꾼 뒤 종료 문구를 출력하고 끝납니다.
    따옴표 오류는 (error) 문구로 출력하고, 예상하지 못한 예외는 내용 대신
    고정 문구를 (error) 형식으로 출력한 뒤 다음 입력을 받습니다.
    """
    command = Command()
    while True:
        try:
            user_input = input("mini-redis> ")

        except EOFError:
            print("")
            print(EXIT_MESSAGE)
            break

        except KeyboardInterrupt:
            print("")
            print(EXIT_MESSAGE)
            break

        try:
            try:
                tokens = tokenize(user_input)
            except ParserError as e:
                print(f"(error) {e}")
                continue

            if not tokens:
                continue

            if len(tokens) == 1 and tokens[0].lower() in ("exit", "quit"):
                print(EXIT_MESSAGE)
                break

            reply = command.execute(tokens)
            print(make_msg(reply))

        except Exception:
            print(f"(error) {UNEXPECTED_ERROR}")
