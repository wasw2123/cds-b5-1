"""해시 분포 측정 (Step 2 학습 실험)

두 가지 키 묶음을 해시맵에 넣고 버킷별 체인 길이를 센다.
- "user:1" ~ "user:10000": 접두사가 같고 숫자만 다른 규칙적인 키
- words_10000.txt: 실제 영어 단어 1만 개 (첫 글자 a~z별로 거의 같은 개수)
내 해시 함수와 "문자 코드 합" 해시를 같은 조건에서 비교한다.

실행 (루트에서):
    uv run python -m scripts.measure_hash
"""

import math
from pathlib import Path
from typing import Callable

from mini_redis.hash_map import HashMap

WORDS_FILE = Path(__file__).parent / "words_10000.txt"
# 체인 길이별 버킷 개수를 이 길이까지 따로 세고, 넘는 것은 마지막 칸에 모은다.
HISTOGRAM_MAX = 6


def ord_sum_hash(hm: HashMap[int]) -> Callable[[str], int]:
    """비교용: 문자 코드를 더하기만 하는 해시. 글자 순서를 반영하지 않는다."""

    def _hash(text: str) -> int:
        total = 0
        for ch in text:
            total += ord(ch)
        return total % hm.capacity

    return _hash


def chain_lengths(hm: HashMap[int]) -> list[int]:
    """버킷마다 체인 길이. 버킷이 None이면 0."""
    lengths: list[int] = []
    for dll in hm.buckets:
        lengths.append(dll.size if dll is not None else 0)
    return lengths


def load_words() -> list[str]:
    return WORDS_FILE.read_text(encoding="utf-8").split()


def measure(name: str, hm: HashMap[int], keys: list[str]) -> None:
    for i, key in enumerate(keys):
        hm.put(key, i)

    lengths = chain_lengths(hm)
    capacity = hm.capacity
    used = sum(1 for n in lengths if n > 0)
    empty = capacity - used
    expected_empty = capacity * math.exp(-len(keys) / capacity)

    histogram = [0] * (HISTOGRAM_MAX + 1)
    for n in lengths:
        histogram[min(n, HISTOGRAM_MAX)] += 1

    print(f"[{name}]")
    print(f"  키 개수            {hm.size()}")
    print(f"  capacity           {capacity}")
    print(f"  쓰인 버킷          {used}")
    print(f"  빈 버킷            {empty}  (고르게 퍼졌을 때 기대값 약 {expected_empty:.0f})")
    print(f"  가장 긴 체인       {max(lengths)}")
    print(f"  쓰인 버킷 평균 체인 {hm.size() / used:.2f}")
    print("  체인 길이별 버킷 수")
    for length, count in enumerate(histogram):
        label = f"{length}+" if length == HISTOGRAM_MAX else f"{length}"
        print(f"    {label:>3}: {count}")
    print()


def ord_sum_map() -> HashMap[int]:
    """_hash만 문자 코드 합 해시로 바꾼 해시맵 (hash_map.py는 고치지 않음)"""
    hm: HashMap[int] = HashMap()
    hm._hash = ord_sum_hash(hm)  # type: ignore[method-assign]
    return hm


def main() -> None:
    user_keys = [f"user:{i}" for i in range(1, 10001)]
    words = load_words()

    measure("user:i / 내 해시 (value * 31 + ord) % capacity", HashMap(), user_keys)
    measure("user:i / 문자 코드 합 % capacity", ord_sum_map(), user_keys)
    measure("영어 단어 / 내 해시 (value * 31 + ord) % capacity", HashMap(), words)
    measure("영어 단어 / 문자 코드 합 % capacity", ord_sum_map(), words)


if __name__ == "__main__":
    main()
