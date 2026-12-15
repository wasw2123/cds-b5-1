import pytest

from mini_redis.store import Item, Store


# ---------------------------------------------------------------------------
# 공통 검사 도우미
# ---------------------------------------------------------------------------


def state(store: Store) -> list[tuple[str, str]]:
    """저장된 (키, 밸류) 목록을 정렬해 돌려준다.

    돌려주기 전에 저장소의 공개 메서드끼리 서로 맞는지 함께 확인한다.
    - keys()에 같은 키가 두 번 나오지 않는다
    - dbsize()가 keys()의 개수와 같다
    - keys()의 모든 키는 exists()가 True이고 get()이 None이 아니다
    - 해시맵에는 Item이 들어 있고, 그 value가 get() 결과와 같다
    """
    keys = sorted(store.keys())
    assert all(a != b for a, b in zip(keys, keys[1:]))
    assert store.dbsize() == len(keys)

    found: list[tuple[str, str]] = []
    for key in keys:
        assert store.exists(key) is True
        value = store.get(key)
        assert value is not None
        item = store.hm.get(key)
        assert isinstance(item, Item)
        assert item.value == value
        found.append((key, value))
    return found


@pytest.fixture
def store() -> Store:
    return Store()


# --- 빈 저장소 --------------------------------------------------------------


def test_empty(store: Store) -> None:
    assert store.dbsize() == 0
    assert store.keys() == []
    assert store.get("a") is None
    assert store.exists("a") is False
    assert store.delete("a") is False
    assert state(store) == []


# --- set / get --------------------------------------------------------------


def test_set_returns_true_and_get_returns_value(store: Store) -> None:
    assert store.set("a", "1") is True
    assert store.get("a") == "1"
    assert state(store) == [("a", "1")]


def test_set_stores_item_not_raw_string(store: Store) -> None:
    store.set("a", "1")
    item = store.hm.get("a")
    assert isinstance(item, Item)
    assert item.value == "1"


def test_overwrite_keeps_size_and_replaces_item(store: Store) -> None:
    """덮어쓰면 개수는 그대로, Item은 새 객체로 바뀐다 (Step 7: 덮어쓰기 시 TTL 초기화의 바탕)"""
    store.set("a", "1")
    first = store.hm.get("a")
    store.set("a", "2")
    second = store.hm.get("a")

    assert store.get("a") == "2"
    assert store.dbsize() == 1
    assert first is not second
    assert state(store) == [("a", "2")]


def test_get_missing_key_in_non_empty_store(store: Store) -> None:
    store.set("a", "1")
    assert store.get("b") is None
    assert state(store) == [("a", "1")]


@pytest.mark.parametrize("value", ["", "OK", "(nil)", "홍길동", "a b", 'say "hi"'])
def test_values_are_returned_as_is(store: Store, value: str) -> None:
    """빈 문자열, 상태 문구와 같은 글자, 한글, 공백, 큰따옴표도 저장한 그대로 돌려준다"""
    store.set("k", value)
    assert store.get("k") == value
    assert store.exists("k") is True
    assert state(store) == [("k", value)]


def test_keys_are_case_sensitive(store: Store) -> None:
    store.set("a", "lower")
    store.set("A", "upper")
    assert store.get("a") == "lower"
    assert store.get("A") == "upper"
    assert state(store) == [("A", "upper"), ("a", "lower")]


# --- delete / exists --------------------------------------------------------


def test_delete_twice(store: Store) -> None:
    store.set("a", "1")
    store.set("b", "2")

    assert store.delete("a") is True
    assert store.exists("a") is False
    assert store.get("a") is None
    assert state(store) == [("b", "2")]

    assert store.delete("a") is False
    assert state(store) == [("b", "2")]


def test_delete_missing_key_keeps_others(store: Store) -> None:
    store.set("a", "1")
    assert store.delete("nope") is False
    assert state(store) == [("a", "1")]


def test_delete_key_with_empty_value(store: Store) -> None:
    """밸류가 빈 문자열이어도 키가 있으면 삭제 성공(True)이다"""
    store.set("e", "")
    assert store.delete("e") is True
    assert store.exists("e") is False
    assert state(store) == []


def test_set_after_delete(store: Store) -> None:
    store.set("a", "1")
    store.delete("a")
    store.set("a", "2")
    assert store.get("a") == "2"
    assert state(store) == [("a", "2")]


# --- keys / dbsize ----------------------------------------------------------


def test_keys_returns_each_key_once(store: Store) -> None:
    for key in ["user:1", "user:2", "user:3"]:
        store.set(key, "v")
    store.set("user:2", "w")
    assert sorted(store.keys()) == ["user:1", "user:2", "user:3"]
    assert store.dbsize() == 3


def test_many_keys_with_overwrite_and_delete(store: Store) -> None:
    expected: list[tuple[str, str]] = []
    for i in range(200):
        store.set(f"k{i}", str(i))
    for i in range(0, 200, 2):
        store.set(f"k{i}", f"new{i}")
    for i in range(0, 200, 4):
        assert store.delete(f"k{i}") is True
    for i in range(200):
        if i % 4 == 0:
            continue
        expected.append((f"k{i}", f"new{i}" if i % 2 == 0 else str(i)))

    assert store.dbsize() == 150
    assert state(store) == sorted(expected)


# --- 내부 함수를 거치는지 (Step 5, 7에서 만료 확인·정리가 들어갈 자리) --------------


def test_key_commands_go_through_get_item(store: Store, monkeypatch: pytest.MonkeyPatch) -> None:
    """get, exists, delete가 모두 _get_item으로 조회한다.

    _get_item이 "없다"고 하면 (Step 7의 만료된 키) 해시맵에 키가 있어도 없는 키처럼 동작해야 한다.
    """
    store.set("a", "1")
    asked: list[str] = []

    def expired(key: str) -> Item | None:
        asked.append(key)
        return None

    monkeypatch.setattr(store, "_get_item", expired)

    assert store.get("a") is None
    assert store.exists("a") is False
    assert store.delete("a") is False
    assert asked == ["a", "a", "a"]
    assert store.hm.get("a") is not None


def test_delete_goes_through_remove_item(store: Store, monkeypatch: pytest.MonkeyPatch) -> None:
    """delete는 해시맵을 직접 지우지 않고 _remove_item을 거친다"""
    store.set("a", "1")
    removed: list[str] = []
    original = store._remove_item

    def spy(key: str) -> Item | None:
        removed.append(key)
        return original(key)

    monkeypatch.setattr(store, "_remove_item", spy)

    assert store.delete("a") is True
    assert removed == ["a"]
    assert state(store) == []


def test_internal_functions_on_missing_key(store: Store) -> None:
    store.set("a", "1")
    assert store._get_item("nope") is None
    assert store._remove_item("nope") is None
    assert state(store) == [("a", "1")]


def test_internal_functions_on_existing_key(store: Store) -> None:
    """_get_item은 지우지 않고 Item을, _remove_item은 지운 Item을 돌려준다"""
    store.set("a", "1")
    store.set("b", "2")
    stored = store.hm.get("a")

    got = store._get_item("a")
    assert got is stored
    assert state(store) == [("a", "1"), ("b", "2")]

    removed = store._remove_item("a")
    assert removed is stored
    assert state(store) == [("b", "2")]
