from typing import Callable

from mini_redis.hash_map import HashMap
from mini_redis.reply import Reply, ReplyType
from mini_redis.store import Store

OOM = "사용중인 메모리가 최대 메모리를 초과했습니다. OOM(Out of memory)"
EMPTY_COMMAND = "명령을 입력하지 않으셨습니다."
UNKNOWN_COMMAND = "잘못된 명령입니다. 입력한 명령은 <{command_name}> 입니다."
WRONG_ARGS = "<{command_name}>의 인자 개수에 오류가 있습니다. {arg_count}개 인자를 넣어주세요."

class Command:
    """
    명령 계층
    토큰 목록을 받아 명령 표에서 찾고, 스토어를 호출해 결과를 응답 객체로 반환합니다.
    명령 표는 명령 이름(소문자) → (인자 개수, 메서드)입니다.
    """
    def __init__(self) -> None:
        self.store: Store = Store()
        self.commands: HashMap[tuple[int, Callable[..., Reply]]] = HashMap()
        self.commands.put("set", (2, self.set))
        self.commands.put("get", (1, self.get))
        self.commands.put("del", (1, self.delete))
        self.commands.put("exists", (1, self.exists))
        self.commands.put("dbsize", (0, self.dbsize))
        self.commands.put("keys", (0, self.keys))

    def set(self, key: str, value: str) -> Reply:
        """
        키와 밸류를 저장합니다.
        성공하면 STATUS "OK", 실패하면 ERROR OOM 응답을 반환합니다.
        """
        result = self.store.set(key, value)
        return Reply(ReplyType.STATUS, "OK") if result is True else Reply(ReplyType.ERROR, OOM)

    def get(self, key: str) -> Reply:
        """
        키의 밸류를 조회합니다.
        있으면 BULK 밸류, 없으면 NIL 응답을 반환합니다.
        """
        result = self.store.get(key)
        return Reply(ReplyType.BULK, result) if result is not None else Reply(ReplyType.NIL, result)

    def delete(self, key: str) -> Reply:
        """
        키를 삭제합니다.
        삭제하면 INTEGER 1, 없으면 INTEGER 0 응답을 반환합니다.
        """
        result = self.store.delete(key)
        return Reply(ReplyType.INTEGER, 1) if result else Reply(ReplyType.INTEGER, 0)

    def exists(self, key: str) -> Reply:
        """
        키가 있는지 확인합니다.
        있으면 INTEGER 1, 없으면 INTEGER 0 응답을 반환합니다.
        """
        result = self.store.exists(key)
        return Reply(ReplyType.INTEGER, 1) if result else Reply(ReplyType.INTEGER, 0)

    def dbsize(self) -> Reply:
        """
        저장된 키의 개수를 INTEGER 응답으로 반환합니다.
        """
        return Reply(ReplyType.INTEGER, self.store.dbsize())

    def keys(self) -> Reply:
        """
        모든 키를 ARRAY 응답으로 반환합니다. 순서는 보장하지 않습니다.
        """
        return Reply(ReplyType.ARRAY, self.store.keys())

    def execute(self, command_list: list[str]) -> Reply:
        """
        토큰 목록을 받아 명령을 실행하고 응답을 반환합니다.
        명령 이름 확인 → 인자 개수 확인 → 메서드 호출 순서로 진행합니다.
        빈 목록, 없는 명령, 인자 개수 오류는 ERROR 응답을 반환합니다.
        """
        if not command_list:
            return Reply(ReplyType.ERROR, EMPTY_COMMAND)

        command_name = command_list[0].strip().lower()
        args = command_list[1:]
        command_stats = self.commands.get(command_name)
        if command_stats is None:
            return Reply(ReplyType.ERROR, UNKNOWN_COMMAND.format(command_name=command_name))

        arg_count, func = command_stats

        if len(args) != arg_count:
            return Reply(ReplyType.ERROR, WRONG_ARGS.format(command_name=command_name, arg_count=arg_count))
                
        return func(*args)