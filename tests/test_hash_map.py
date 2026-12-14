import pytest

from mini_redis.hash_map import Entry, HashMap, HashMapError


# ---------------------------------------------------------------------------
# 공통 검사 도우미
# ---------------------------------------------------------------------------


def items(hm: HashMap[object]) -> list[tuple[str, object]]:
    """저장된 (키, 밸류) 목록을 돌려준다.

    돌려주기 전에 해시맵 내부가 올바른지 함께 확인한다.
    - 버킷 개수가 capacity와 같다
    - 모든 엔트리가 _hash(key)가 가리키는 버킷에 들어 있다 (확장 후 재배치 확인)
    - 같은 키가 두 번 들어 있지 않다
    - 체인 노드 개수의 합이 size()와 같다
    - 적재율이 0.75를 넘지 않는다
    """
    assert len(hm.buckets) == hm.capacity
    found: list[tuple[str, object]] = []
    for index, dll in enumerate(hm.buckets):
        if dll is None:
            continue
        for node in dll:
            assert hm._hash(node.data.key) == index
            found.append((node.data.key, node.data.value))
    sorted_keys = sorted(key for key, _ in found)
    assert all(a != b for a, b in zip(sorted_keys, sorted_keys[1:]))
    assert len(found) == hm.size()
    assert hm.size() <= hm.capacity * 0.75
    return sorted(found)


@pytest.fixture
def hm() -> HashMap[object]:
    return HashMap()


@pytest.fixture
def collided(monkeypatch: pytest.MonkeyPatch) -> HashMap[object]:
    """모든 키가 0번 버킷 하나에 몰리는 해시맵 (강제 충돌)"""
    hm: HashMap[object] = HashMap()
    monkeypatch.setattr(hm, "_hash", lambda text: 0)
    return hm


# --- 빈 해시맵 --------------------------------------------------------------


def test_empty(hm: HashMap[object]) -> None:
    assert hm.size() == 0
    assert hm.capacity == 8
    assert hm.keys() == []
    assert hm.get("a") is None
    assert hm.contains("a") is False
    assert hm.remove("a") is None
    assert items(hm) == []


# --- put / get --------------------------------------------------------------


def test_put_and_get(hm: HashMap[object]) -> None:
    hm.put("name", "kim")
    hm.put("age", 20)

    assert hm.get("name") == "kim"
    assert hm.get("age") == 20
    assert hm.size() == 2
    assert items(hm) == [("age", 20), ("name", "kim")]


def test_overwrite_keeps_size(hm: HashMap[object]) -> None:
    hm.put("name", "kim")
    hm.put("name", "lee")

    assert hm.get("name") == "lee"
    assert hm.size() == 1
    assert items(hm) == [("name", "lee")]


def test_overwrite_keeps_same_entry_object(hm: HashMap[object]) -> None:
    hm.put("name", "kim")
    before = list(hm.buckets[hm._hash("name")] or [])[0].data
    hm.put("name", "lee")
    after = list(hm.buckets[hm._hash("name")] or [])[0].data

    assert before is after
    assert after.value == "lee"


def test_get_missing_key_in_used_bucket(collided: HashMap[object]) -> None:
    collided.put("a", 1)

    assert collided.get("b") is None
    assert collided.contains("b") is False


def test_value_none_is_distinguished_by_contains(hm: HashMap[object]) -> None:
    hm.put("n", None)

    assert hm.get("n") is None
    assert hm.contains("n") is True
    assert hm.size() == 1


def test_keys_with_surrounding_spaces_are_different_keys(hm: HashMap[object]) -> None:
    """_hash가 앞뒤 공백을 제거하므로 같은 버킷에 들어가지만, 키는 서로 다르다"""
    hm.put("a", 1)
    hm.put(" a ", 2)

    assert hm._hash("a") == hm._hash(" a ")
    assert hm.get("a") == 1
    assert hm.get(" a ") == 2
    assert hm.size() == 2


# --- 강제 충돌 (한 버킷에 체인) --------------------------------------------


def test_collision_put_get_overwrite(collided: HashMap[object]) -> None:
    for i in range(5):
        collided.put(f"k{i}", i)
    collided.put("k3", 30)

    assert [collided.get(f"k{i}") for i in range(5)] == [0, 1, 2, 30, 4]
    assert collided.size() == 5
    assert sum(1 for b in collided.buckets if b is not None) == 1
    assert items(collided) == [("k0", 0), ("k1", 1), ("k2", 2), ("k3", 30), ("k4", 4)]


@pytest.mark.parametrize("target", ["k0", "k2", "k4"], ids=["front", "middle", "back"])
def test_collision_remove(collided: HashMap[object], target: str) -> None:
    for i in range(5):
        collided.put(f"k{i}", i)

    assert collided.remove(target) == int(target[1])
    assert collided.get(target) is None
    assert collided.contains(target) is False
    assert collided.size() == 4
    rest = [f"k{i}" for i in range(5) if f"k{i}" != target]
    assert [collided.get(k) for k in rest] == [int(k[1]) for k in rest]
    assert items(collided) == [(k, int(k[1])) for k in rest]


def test_collision_survives_resize(collided: HashMap[object]) -> None:
    """한 버킷의 긴 체인이 확장 두 번(8 -> 16 -> 32)을 거쳐도 모두 남는다"""
    for i in range(13):
        collided.put(f"k{i}", i)

    assert collided.capacity == 32
    assert collided.size() == 13
    assert items(collided) == sorted((f"k{i}", i) for i in range(13))


# --- remove -----------------------------------------------------------------


def test_remove_returns_value_and_decrements(hm: HashMap[object]) -> None:
    hm.put("a", 1)
    hm.put("b", 2)

    assert hm.remove("a") == 1
    assert hm.size() == 1
    assert items(hm) == [("b", 2)]


def test_remove_twice_returns_none(hm: HashMap[object]) -> None:
    hm.put("a", 1)
    hm.remove("a")

    assert hm.remove("a") is None
    assert hm.size() == 0


def test_remove_missing_key_in_used_bucket_keeps_size(collided: HashMap[object]) -> None:
    collided.put("a", 1)

    assert collided.remove("b") is None
    assert collided.size() == 1
    assert collided.get("a") == 1


def test_put_after_remove_all(hm: HashMap[object]) -> None:
    for key in ["a", "b", "c"]:
        hm.put(key, key)
    for key in ["a", "b", "c"]:
        hm.remove(key)
    hm.put("a", "again")

    assert hm.size() == 1
    assert items(hm) == [("a", "again")]


# --- 확장 (resize) ----------------------------------------------------------


@pytest.mark.parametrize(
    ("count", "capacity"),
    [(6, 8), (7, 16), (12, 16), (13, 32)],
    ids=["6->8", "7->16", "12->16", "13->32"],
)
def test_resize_boundary(hm: HashMap[object], count: int, capacity: int) -> None:
    """적재율이 정확히 0.75면 확장하지 않고, 넘으면 2배로 확장한다"""
    for i in range(count):
        hm.put(f"key{i}", i)

    assert hm.capacity == capacity
    assert hm.size() == count
    assert items(hm) == sorted((f"key{i}", i) for i in range(count))


def test_overwrite_does_not_trigger_resize(hm: HashMap[object]) -> None:
    for i in range(6):
        hm.put(f"key{i}", i)
    for i in range(6):
        hm.put(f"key{i}", i * 10)

    assert hm.capacity == 8
    assert hm.size() == 6
    assert items(hm) == sorted((f"key{i}", i * 10) for i in range(6))


def test_resize_keeps_all_entries(hm: HashMap[object]) -> None:
    for i in range(7):
        hm.put(f"key{i}", i)

    assert items(hm) == sorted((f"key{i}", i) for i in range(7))


def test_resize_keeps_same_entry_objects(hm: HashMap[object]) -> None:
    hm.put("key0", 0)
    before = list(hm.buckets[hm._hash("key0")] or [])[0].data
    for i in range(1, 7):
        hm.put(f"key{i}", i)

    assert hm.capacity == 16
    after = next(
        node.data for node in hm.buckets[hm._hash("key0")] or [] if node.data.key == "key0"
    )
    assert before is after


def test_many_keys_with_overwrite_and_remove(hm: HashMap[object]) -> None:
    for i in range(1000):
        hm.put(f"key{i}", i)
    for i in range(0, 1000, 2):
        hm.put(f"key{i}", -i)
    for i in range(0, 1000, 4):
        assert hm.remove(f"key{i}") == -i

    expected = sorted(
        (f"key{i}", -i if i % 2 == 0 else i) for i in range(1000) if i % 4 != 0
    )
    assert hm.capacity == 2048
    assert hm.size() == 750
    assert items(hm) == expected
    assert all(hm.get(f"key{i}") is None for i in range(0, 1000, 4))


# --- keys -------------------------------------------------------------------


def test_keys_returns_all_keys_once(hm: HashMap[object]) -> None:
    for i in range(20):
        hm.put(f"key{i}", i)
    hm.put("key3", 33)
    hm.remove("key5")

    assert sorted(hm.keys()) == sorted(f"key{i}" for i in range(20) if i != 5)


def test_keys_returns_independent_list(hm: HashMap[object]) -> None:
    hm.put("a", 1)
    result = hm.keys()
    result.append("b")

    assert hm.keys() == ["a"]
    assert hm.contains("b") is False


# --- _hash ------------------------------------------------------------------


TEXTS = ["", "a", "user:1", "한글키", "a" * 1000]


@pytest.mark.parametrize("text", TEXTS)
def test_hash_is_deterministic_across_instances(text: str) -> None:
    first: HashMap[object] = HashMap()
    second: HashMap[object] = HashMap()

    assert first._hash(text) == second._hash(text)


@pytest.mark.parametrize("text", TEXTS)
def test_hash_is_in_range_after_resize(hm: HashMap[object], text: str) -> None:
    # 7개 -> 16, 13개 -> 32 (확장 경계). 반복 횟수를 size()에 기대지 않고 고정한다.
    for capacity, fill_count in ((8, 0), (16, 7), (32, 13)):
        for i in range(fill_count):
            hm.put(f"fill{i}", 0)
        assert hm.capacity == capacity
        assert 0 <= hm._hash(text) < capacity


@pytest.mark.parametrize("prefix", ["key", "user:", ""])
def test_hash_spreads_keys(hm: HashMap[object], prefix: str) -> None:
    """비슷한 키 1000개가 버킷에 고르게 퍼지는지 (평균 O(1)의 전제)

    기준은 느슨하게 잡았다. 실제 측정값: 쓰인 버킷 608~662개, 가장 긴 체인 3~4.
    모든 키가 한 버킷에 몰리거나, 글자 순서·일부 글자를 무시하는 해시는 실패한다.
    """
    for i in range(1000):
        hm.put(f"{prefix}{i}", i)

    chain_lengths = [len(list(dll)) if dll is not None else 0 for dll in hm.buckets]
    assert hm.capacity == 2048
    assert sum(1 for n in chain_lengths if n > 0) >= 500
    assert max(chain_lengths) <= 8


def test_empty_string_key(hm: HashMap[object]) -> None:
    hm.put("", "empty")

    assert hm.get("") == "empty"
    assert hm.remove("") == "empty"
    assert hm.size() == 0


# --- 내부 메서드 보호 -------------------------------------------------------


def test_insert_into_missing_bucket_raises(hm: HashMap[object]) -> None:
    with pytest.raises(HashMapError, match="_make_dll"):
        hm._insert(0, Entry("a", 1))
    assert hm.size() == 0
    assert hm.buckets[0] is None


def test_change_on_missing_bucket_raises(hm: HashMap[object]) -> None:
    with pytest.raises(HashMapError, match="_make_dll"):
        hm._change(0, "a", 1)
    assert hm.size() == 0
    assert hm.buckets[0] is None
