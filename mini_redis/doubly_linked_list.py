




from typing import Generic, Iterator, TypeVar

class DLLError(Exception):
    """이중 연결 리스트 관련 에러"""


class Node:
    """
    이중 연결 리스트의 노드
    prev, next 값을 가지고 더미 판단에 사용
    """
    def __init__(self) -> None:
        self.prev: Node | None = None
        self.next: Node | None = None

T = TypeVar("T")

class DataNode(Node, Generic[T]):
    """
    데이터를 보관할 수 있는 노드입니다.
    """
    def __init__(self, data: T) -> None:
        super().__init__()
        self.data = data

class DoublyLinkedList(Generic[T]):
    """
    이중 연결 리스트입니다.
    """
    def __init__(self) -> None:
        self.head: Node = Node()
        self.tail: Node = Node()
        self.head.next = self.tail
        self.tail.prev = self.head
        self.size: int = 0

    def insert_front(self, data: T) -> DataNode[T]:
        """
        가장 앞에 노드를 생성합니다.
        생성된 노드를 반환합니다.
        시간 복잡도 1
        """
        new_node = DataNode(data)
        new_node.prev = self.head
        new_node.next = self.head.next
        self.head.next.prev = new_node
        self.head.next = new_node
        self.size += 1
        return new_node

    def insert_back(self, data: T) -> DataNode[T]:
        """
        가장 뒤에 노드를 생성합니다.
        생성된 노드를 반환합니다.
        시간 복잡도 1
        """
        new_node = DataNode(data)
        new_node.next = self.tail
        new_node.prev = self.tail.prev
        self.tail.prev.next = new_node
        self.tail.prev = new_node
        self.size += 1
        return new_node

    def remove_node(self, node: DataNode[T]) -> DataNode[T]:
        """
        지정한 노드를 제거합니다.
        """
        if node.next is None or node.prev is None:
            raise DLLError("리스트에 없는 노드입니다.")
        node.next.prev, node.prev.next = node.prev, node.next
        node.prev, node.next = None, None
        self.size -= 1
        return node
        

    def remove_front(self) -> DataNode[T] | None:
        """
        가장 앞 노드를 제거합니다.
        해당 노드를 반환합니다.
        노드가 없는 경우 None을 반환합니다.
        시간 복잡도 1
        """
        if self.size == 0:
            return None
        return self.remove_node(self.head.next)

    def remove_back(self) -> DataNode[T] | None:
        """
        가장 뒷 노드를 제거합니다.
        해당 노드를 반환합니다.
        노드가 없는 경우 None을 반환합니다.
        시간 복잡도 1
        """
        if self.size == 0:
            return None
        return self.remove_node(self.tail.prev)

    def move_to_front(self, node: DataNode[T]) -> None:
        """
        노드를 가장 앞으로 이동합니다.
        시간 복잡도 1
        """
        if node.next is None or node.prev is None:
            raise DLLError("리스트에 없는 노드입니다.")
        node.next.prev, node.prev.next = node.prev, node.next
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev, self.head.next = node, node

    def __iter__(self) -> Iterator[DataNode]:
        """
        노드를 순환하며 하나씩 반환합니다.
        시간 복잡도 n
        """
        node = self.head.next
        while isinstance(node, DataNode[T]):
            next_node = node.next
            yield node
            node = next_node
