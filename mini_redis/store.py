
from datetime import datetime

from mini_redis.hash_map import HashMap


class Item:
    """
    값과 상태를 가지는 객체
    """
    def __init__(self, value: str, ttl: datetime | None = None) -> None:
        self.value = value
        self.ttl = ttl

class Store:
    """
    저장소
    키마다 아이템을 해시맵에 저장합니다.
    키 조회는 _get_item, 키 삭제는 _remove_item을 거칩니다.
    """
    def __init__(self) -> None:
        self.hm: HashMap[Item] = HashMap()

    def _get_item(self, key: str) -> Item | None:
        """
        키를 받아서 아이템을 반환합니다. 없으면 None을 반환합니다.
        키 기반 명령은 모두 이 함수로 조회합니다.
        Step 7에서 만료 확인을 여기에 추가합니다.
        """
        return self.hm.get(key)

    def _remove_item(self, key: str) -> Item | None:
        """
        키를 받아서 삭제하고 삭제한 아이템을 반환합니다. 없으면 None을 반환합니다.
        키 삭제는 모두 이 함수를 거칩니다.
        Step 5, 7에서 LRU 리스트, 메모리, 힙 정리를 여기에 추가합니다.
        """
        return self.hm.remove(key)

    def set(self, key: str, value: str) -> bool:
        """
        키와 밸류(str)를 받아서 해시맵에 저장합니다.
        성공 True, 실패 False를 반환합니다.
        """
        self.hm.put(key, Item(value))
        return True

    def get(self, key: str) -> str | None:
        """
        키를 받아서 밸류가 있는지 조회합니다.
        있으면 밸류를, 없으면 None을 반환합니다.
        """
        item = self._get_item(key)
        return item.value if item is not None else None

    def delete(self, key: str) -> bool:
        """
        키를 받아서 삭제합니다.
        삭제하면 True, 없으면 False를 반환합니다.
        """
        if self._get_item(key) is None:
            return False
        return bool(self._remove_item(key))

    def exists(self, key: str) -> bool:
        """
        키를 받아서 있는지 확인합니다.
        있으면 True, 없으면 False를 반환합니다.
        """
        return self._get_item(key) is not None

    def dbsize(self) -> int:
        """
        현재 저장된 키의 개수를 반환합니다.
        """
        return self.hm.size()

    def keys(self) -> list[str]:
        """
        모든 키를 리스트로 반환합니다. 순서는 보장하지 않습니다.
        """
        return self.hm.keys()
