
import pytest

from mini_redis.doubly_linked_list import DataNode, DLLError, DoublyLinkedList

@pytest.fixture
def common_list() -> DoublyLinkedList:
    dll = DoublyLinkedList()
    dll.insert_back(1)
    dll.insert_back(2)
    dll.insert_back(3)
    return dll

def rev_iter(dll: DoublyLinkedList):
    node = dll.tail.prev
    while isinstance(node, DataNode):
        prev_node = node.prev
        yield node
        node = prev_node

def test_insert_front(common_list):
    result = common_list.insert_front(4)
    common_iterated = [i.data for i in common_list]
    common_rev_iterated = [i.data for i in rev_iter(common_list)]
    
    assert common_iterated == [4, 1, 2, 3]
    assert common_iterated == common_rev_iterated[::-1]
    assert isinstance(result, DataNode)
    assert result is common_list.head.next
    assert common_list.size == 4


# ---------------------------------------------------------------------------
# 이하 공통 검사 도우미를 쓰는 테스트
# ---------------------------------------------------------------------------


def values(dll: DoublyLinkedList) -> list[object]:
    """정방향 데이터 목록을 돌려준다.

    돌려주기 전에 세 가지를 함께 확인한다.
    - 역방향(prev)을 뒤집은 순서가 정방향(next)과 같다
    - 노드 개수가 size와 같다
    - 양 끝 더미의 바깥쪽 연결은 비어 있다
    """
    forward = [node.data for node in dll]
    backward = [node.data for node in rev_iter(dll)]
    assert forward == backward[::-1]
    assert len(forward) == dll.size
    assert dll.head.prev is None
    assert dll.tail.next is None
    return forward


def nodes(dll: DoublyLinkedList) -> list[DataNode]:
    return list(dll)


# --- 빈 리스트 -------------------------------------------------------------


def test_empty_list():
    dll = DoublyLinkedList()
    assert values(dll) == []
    assert dll.head.next is dll.tail
    assert dll.tail.prev is dll.head


def test_insert_front_into_empty():
    dll = DoublyLinkedList()
    node = dll.insert_front("A")
    assert values(dll) == ["A"]
    assert dll.head.next is node
    assert dll.tail.prev is node


# --- insert_back -----------------------------------------------------------


def test_insert_back(common_list):
    result = common_list.insert_back(4)
    assert values(common_list) == [1, 2, 3, 4]
    assert result is common_list.tail.prev


def test_insert_back_into_empty():
    dll = DoublyLinkedList()
    node = dll.insert_back("A")
    assert values(dll) == ["A"]
    assert dll.head.next is node
    assert dll.tail.prev is node


def test_same_value_twice_makes_two_nodes():
    dll = DoublyLinkedList()
    first = dll.insert_back("A")
    second = dll.insert_back("A")
    assert values(dll) == ["A", "A"]
    assert first is not second


# --- remove_node -----------------------------------------------------------


@pytest.mark.parametrize(
    "index, expected",
    [
        (0, [2, 3]),  # 맨 앞
        (1, [1, 3]),  # 가운데
        (2, [1, 2]),  # 맨 뒤
    ],
)
def test_remove_node(common_list, index, expected):
    target = nodes(common_list)[index]
    result = common_list.remove_node(target)
    assert result is target
    assert values(common_list) == expected
    assert target.prev is None
    assert target.next is None


def test_remove_last_remaining_node():
    dll = DoublyLinkedList()
    node = dll.insert_back("A")
    dll.remove_node(node)
    assert values(dll) == []
    assert dll.head.next is dll.tail
    assert dll.tail.prev is dll.head


def test_insert_after_remove_all(common_list):
    for node in nodes(common_list):
        common_list.remove_node(node)
    common_list.insert_front("X")
    common_list.insert_back("Y")
    assert values(common_list) == ["X", "Y"]


# --- remove_front / remove_back --------------------------------------------


def test_remove_front(common_list):
    first = common_list.head.next
    result = common_list.remove_front()
    assert result is first
    assert result.data == 1
    assert values(common_list) == [2, 3]


def test_remove_back(common_list):
    last = common_list.tail.prev
    result = common_list.remove_back()
    assert result is last
    assert result.data == 3
    assert values(common_list) == [1, 2]


def test_remove_front_and_back_until_empty(common_list):
    assert common_list.remove_back().data == 3
    assert common_list.remove_front().data == 1
    assert common_list.remove_back().data == 2
    assert values(common_list) == []


@pytest.mark.parametrize("method", ["remove_front", "remove_back"])
def test_remove_end_on_empty_returns_none(method):
    dll = DoublyLinkedList()
    assert getattr(dll, method)() is None
    assert getattr(dll, method)() is None  # 두 번 불러도 size가 음수가 되지 않음
    assert values(dll) == []
    assert dll.size == 0


# --- move_to_front ---------------------------------------------------------


@pytest.mark.parametrize(
    "index, expected",
    [
        (0, [1, 2, 3]),  # 이미 맨 앞
        (1, [2, 1, 3]),  # 가운데
        (2, [3, 1, 2]),  # 맨 뒤
    ],
)
def test_move_to_front(common_list, index, expected):
    target = nodes(common_list)[index]
    common_list.move_to_front(target)
    assert values(common_list) == expected
    assert common_list.head.next is target
    assert common_list.size == 3


def test_move_to_front_keeps_same_node_object(common_list):
    """해시맵 엔트리가 들고 있는 노드 참조가 계속 유효해야 한다."""
    target = nodes(common_list)[2]
    common_list.move_to_front(target)
    common_list.remove_node(target)
    assert values(common_list) == [1, 2]


def test_move_to_front_single_node():
    dll = DoublyLinkedList()
    node = dll.insert_back("A")
    dll.move_to_front(node)
    assert values(dll) == ["A"]


# --- 리스트에 없는 노드 -----------------------------------------------------


def test_remove_node_twice_raises(common_list):
    target = nodes(common_list)[1]
    common_list.remove_node(target)
    with pytest.raises(DLLError):
        common_list.remove_node(target)
    assert values(common_list) == [1, 3]  # 에러 뒤에도 리스트는 그대로


def test_move_removed_node_raises(common_list):
    target = nodes(common_list)[1]
    common_list.remove_node(target)
    with pytest.raises(DLLError):
        common_list.move_to_front(target)
    assert values(common_list) == [1, 3]


@pytest.mark.parametrize("method", ["remove_node", "move_to_front"])
def test_never_inserted_node_raises(common_list, method):
    with pytest.raises(DLLError):
        getattr(common_list, method)(DataNode(99))
    assert values(common_list) == [1, 2, 3]


# --- 순회 ------------------------------------------------------------------


def test_iter_yields_data_nodes_only(common_list):
    result = nodes(common_list)
    assert all(isinstance(node, DataNode) for node in result)
    assert common_list.head not in result
    assert common_list.tail not in result


def test_remove_current_node_while_iterating(common_list):
    seen = []
    for node in common_list:
        seen.append(node.data)
        common_list.remove_node(node)
    assert seen == [1, 2, 3]
    assert values(common_list) == []


def test_iter_is_repeatable(common_list):
    assert values(common_list) == [1, 2, 3]
    assert values(common_list) == [1, 2, 3]


# --- 여러 동작 섞기 ---------------------------------------------------------


def test_lru_like_sequence():
    """LRU(Least Recently Used) 순서 리스트처럼 쓰는 흐름.

    SET a, SET b, SET c → GET a(앞으로) → 가장 오래된 것 제거(b) → SET d
    """
    dll = DoublyLinkedList()
    a = dll.insert_front("a")
    dll.insert_front("b")
    dll.insert_front("c")
    assert values(dll) == ["c", "b", "a"]

    dll.move_to_front(a)
    assert values(dll) == ["a", "c", "b"]

    evicted = dll.remove_back()
    assert evicted.data == "b"
    assert values(dll) == ["a", "c"]

    dll.insert_front("d")
    assert values(dll) == ["d", "a", "c"]
