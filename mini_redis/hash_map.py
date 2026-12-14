from typing import Generic, TypeVar

from mini_redis.doubly_linked_list import DoublyLinkedList


V = TypeVar("V")

class HashMapError(Exception):
    """해시맵 관련 에러"""

class Entry(Generic[V]):
    """
    신규 노드를 제작하기 위한 데이터를 가진 엔트리 객체
    """
    def __init__(self, key: str, value: V) -> None:
        self.key: str = key
        self.value: V = value

class HashMap(Generic[V]):
    """
    해시맵
    기본 수용량 8 이후 75%가 초과됐을 때 2배로 증가합니다.
    충돌은 버킷마다 이중연결리스트로 체이닝합니다.
    """
    def __init__(self) -> None:
        self.capacity: int = 8
        self.buckets: list[DoublyLinkedList[Entry[V]] | None] = [None for _ in range(self.capacity)]
        self.count: int = 0


    def _hash(self, text: str) -> int:
        """
        key를 받아 캐파시티에 대응하는 버킷 인덱스(0 ~ 캐파시티-1)를 반환합니다.
        앞뒤 공백을 제거하고 계산합니다.
        """
        value = 0
        prime = 31
        for t in str(text).strip():
            value = (value * prime + ord(t)) % self.capacity
        return value

    def put(self, key:str, value: V) -> None:
        """
        키와 밸류를 받아 해시맵에 저장합니다.
        이미 있는 키면 밸류만 변경합니다.
        시간 복잡도 1에 수렴 (최악 n)
        사이즈가 증가할 때 시간 복잡도 n
        """
        index = self._hash(key)

        self._make_dll(index)
        changed = self._change(index, key, value)
        if changed:
            return
        self._insert(index, Entry(key, value))

        if self.capacity * 0.75 < self.count:
            self._resize()

    def _make_dll(self, index: int) -> None:
        """
        해시맵에 버킷이 None인 경우 이중연결리스트를 만들어줍니다.
        """
        if self.buckets[index] is None:
            self.buckets[index] = DoublyLinkedList()

    def _change(self, index: int, key: str, value: V) -> bool:
        """
        키는 같고 밸류를 변경할 때 사용합니다.
        변경하면 True, 같은 키가 없으면 False를 반환합니다.
        버킷이 None이면 HashMapError를 발생시킵니다.
        시간 복잡도 n (n은 버킷의 체인 길이)
        """
        dll = self.buckets[index]
        if dll is None:
            raise HashMapError("_make_dll 함수로 버킷에 이중연결리스트를 먼저 만들어야 합니다.")

        for node in dll:
            if node.data.key == key:
                node.data.value = value
                return True
        return False

    def _insert(self, index: int, entry: Entry[V]) -> None:
        """
        버킷에 신규 노드를 삽입합니다.
        버킷이 None이면 HashMapError를 발생시킵니다.
        """
        dll = self.buckets[index]
        if dll is None:
            raise HashMapError("_make_dll 함수로 버킷에 이중연결리스트를 먼저 만들어야 합니다.")

        dll.insert_back(entry)
        self.count += 1

    def _resize(self) -> None:
        """
        캐파시티를 2배로 증가시키고 노드를 재배치합니다.
        시간 복잡도 n
        """
        old_buckets = self.buckets

        self.capacity *= 2
        self.buckets = [None for _ in range(self.capacity)]
        self.count = 0

        for dll in old_buckets:
            if dll is not None:
                for node in dll:
                    index = self._hash(node.data.key)
                    self._make_dll(index)
                    self._insert(index, node.data)

    def get(self, key: str) -> V | None:
        """
        키를 검색하면 밸류를 반환합니다. 해당 키가 없으면 None을 반환합니다.
        시간 복잡도 1에 수렴 (최악 n)
        """
        index = self._hash(key)
        dll = self.buckets[index]
        if dll is None:
            return None
        
        for node in dll:
            if node.data.key == key:
                return node.data.value
        return None

    def remove(self, key: str) -> V | None:
        """
        키를 받고 있으면 삭제하고 해당 밸류를 반환합니다.
        없으면 None을 반환합니다.
        시간 복잡도는 1에 수렴 (최악 n)
        """
        index = self._hash(key)
        dll = self.buckets[index] 
        if  dll is None:
            return None

        for node in dll:
            if node.data.key == key:
                del_node = dll.remove_node(node)
                self.count -= 1
                return del_node.data.value

        return None
                
    
    def contains(self, key: str) -> bool:
        """
        키를 받고 Boolean을 반환합니다.
        있으면 True, 없으면 False
        시간 복잡도 1에 수렴 (최악 n)
        """
        index = self._hash(key)
        dll = self.buckets[index]
        if dll is None:
            return False

        for node in dll:
            if node.data.key == key:
                return True
        return False

    def keys(self) -> list[str]:
        """
        모든 키를 리스트로 반환합니다. 순서는 보장하지 않습니다.
        시간 복잡도 n
        """
        return [node.data.key for dll in self.buckets if dll is not None for node in dll]

    def size(self) -> int:
        """
        현재 저장된 키의 개수를 반환합니다.
        """
        return self.count