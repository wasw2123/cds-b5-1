# Mini Redis — 자료구조를 직접 구현하는 작은 키-값 저장소

Redis의 핵심 동작(키-값 저장, LRU(Least Recently Used) 제거, TTL(Time To Live) 만료)을 파이썬으로 다시 만들면서, 그 아래의 자료구조(이중 연결 리스트, 해시맵, 최소 힙)를 직접 구현하는 학습 프로젝트입니다. `dict`(dictionary), `set`, `collections`는 쓰지 않습니다.

## 진행 현황

| 단계 | 내용 | 상태 |
|---|---|---|
| Step 0 | 준비 (폴더 구조, 실행 명령) | 완료 |
| Step 1 | 이중 연결 리스트 | 완료 |
| Step 2 | 해시맵 (체이닝) | 완료 (해시 분포 측정 포함) |
| Step 3~ | 저장소, CLI(Command-Line Interface), 메모리 + LRU, 최소 힙, TTL | 예정 |

## 실행 환경과 명령

- Python 3.14.11 (`.python-version`), 패키지 관리 [uv](https://docs.astral.sh/uv/)
- 외부 의존성 없음

```bash
uv sync
```
```bash
uv run python -m mini_redis
```

> CLI는 아직 구현 전이라 마지막 명령은 지금은 아무것도 출력하지 않습니다.

## 폴더 구조

```text
mini_redis/                 패키지 (import 이름이라 밑줄 사용)
  __main__.py               python -m mini_redis 진입점
  doubly_linked_list.py     Step 1 이중 연결 리스트  ← 구현 완료
  hash_map.py               Step 2 해시맵  ← 구현 완료
  min_heap.py               최소 힙
  store.py                  저장소 (해시맵 + LRU 리스트 + 힙 조합)
  commands.py, parser.py, formatter.py, cli.py   명령 처리와 입출력
scripts/
  measure_hash.py           Step 2 해시 분포 측정 (uv run python -m scripts.measure_hash)
  words_10000.txt           측정용 영어 단어 1만 개
docs/                       단계별 학습 문서와 진행 기록
```

---

## Step 0. 준비

| 결정 | 이유 |
|---|---|
| 패키지 이름 `mini_redis` (처음엔 `mini-redis`) | `-`가 들어간 이름은 `python -m`으로는 실행되지만 `from mini-redis.store import ...`는 `SyntaxError`. import할 이름은 식별자 규칙(영문자·숫자·`_`)을 따라야 함 |
| 실행은 `python -m mini_redis` (`main.py` 삭제) | `-m`은 현재 작업 폴더를 `sys.path`(`sys` = system) 맨 앞에 넣어서 패키지 import가 됨. `python mini_redis/파일.py`로 실행하면 그 파일의 폴더가 들어가 `import mini_redis`가 실패함 |
| Python 3.8 호환 | **결정 보류.** 미션 원문은 "Python 3.8 이상"이고 현재 개발 환경은 3.14. 3.8에서 실행하려면 `list[int]`, `X \| None` 표기를 바꾸거나 `from __future__ import annotations`가 필요함 |

---

## Step 1. 이중 연결 리스트

코드: [`mini_redis/doubly_linked_list.py`](mini_redis/doubly_linked_list.py)

### 미션에서 쓰이는 곳

1. **LRU 순서 리스트**: 맨 앞 = 가장 최근에 쓴 키, 맨 뒤 = 가장 오래 안 쓴 키
   - `SET` 새 키 → `insert_front`
   - `GET` 성공, `SET` 덮어쓰기 → `move_to_front`
   - `DEL`, 만료된 키 정리 → `remove_node`
   - maxmemory 초과 → `remove_back`으로 가장 오래 안 쓴 키를 쫓아냄
2. **해시맵 버킷 체인** (Step 2): 같은 버킷에 온 엔트리를 담고, 순회로 키를 찾음

해시맵이 키로 노드를 찾아 건네주면 리스트는 찾지 않고 연결만 바꿉니다. 그래서 순회를 뺀 모든 연산이 O(1)입니다.

### 구조

```text
[head 더미] ⇄ DataNode ⇄ DataNode ⇄ ... ⇄ [tail 더미]
```

| 클래스 | 역할 |
|---|---|
| `Node` | `prev`, `next`만 가짐. 양 끝 **더미(sentinel) 노드**로 사용 |
| `DataNode(Node, Generic[T])` | `Node` + `data`. 실제 데이터를 담는 노드 |
| `DoublyLinkedList(Generic[T])` | 더미 2개(`head`, `tail`)와 `size`를 가진 리스트 |
| `DLLError` | 리스트에 없는 노드를 삭제·이동하려 할 때 내는 예외 |

### 메서드

| 메서드 | 동작 | 시간 |
|---|---|---|
| `insert_front(data)` / `insert_back(data)` | 맨 앞/뒤에 새 노드를 넣고 **그 노드를 반환** | O(1) |
| `remove_node(node)` | 받은 노드를 빼고 반환. 리스트에 없는 노드면 `DLLError` | O(1) |
| `remove_front()` / `remove_back()` | 맨 앞/뒤 노드를 빼고 반환. 비어 있으면 `None` | O(1) |
| `move_to_front(node)` | 받은 노드를 맨 앞으로. 리스트에 없는 노드면 `DLLError` | O(1) |
| `__iter__()` | 앞에서부터 **노드**를 하나씩 내줌 (`for node in dll:`) | O(n) |
| `size` | 데이터 노드 개수 (속성) | O(1) |

### 설계 결정과 이유

| 결정 | 이유 |
|---|---|
| 양 끝에 더미 노드 | 모든 데이터 노드에 `prev`/`next`가 항상 있어서, 삽입은 "두 노드 사이에 끼우기", 삭제는 "양옆 이어 붙이기" 하나로 끝남. "비었나 / 첫 노드인가 / 마지막인가" 분기가 없음 |
| `head`/`tail`은 바뀌지 않음 | 첫 데이터 노드는 `head.next`, 마지막은 `tail.prev`. 첫 노드 삽입·마지막 노드 삭제 때 `head`/`tail`을 고칠 필요가 없음 |
| 더미는 `Node`, 데이터는 `DataNode` (다른 클래스) | 순회가 `isinstance(node, DataNode)`로 더미를 만나면 멈춤. 데이터 값으로 더미를 구분하면 데이터에 특정 값을 넣을 수 없게 됨 |
| `data` 하나만 가진 범용 리스트 (`Generic[T]`) | 해시맵 체인은 엔트리를, LRU 리스트는 키 문자열을 담음. 리스트 코드 하나를 타입만 바꿔 재사용 |
| 제네릭은 `TypeVar` + `Generic` 문법 | 3.8에서도 동작함 (`class Node[T]` 문법은 3.12부터, PEP(Python Enhancement Proposal) 695) |
| `remove_node`는 키가 아니라 **노드**를 받음 | 키를 받으면 리스트가 노드를 찾아야 해서 O(n). 해시맵 엔트리가 노드 참조를 들고 있다가 건네주면 O(1) |
| `insert_*`는 새 노드를 반환 | 호출한 쪽(해시맵·저장소)이 그 노드를 저장해 두었다가 나중에 `remove_node`/`move_to_front`에 넘기기 위해 |
| 순회는 데이터가 아니라 노드를 내줌 | 해시맵이 체인에서 키를 찾은 뒤 그 노드를 `remove_node`에 넘겨야 하므로 |
| 해시맵은 `head`/`next`를 직접 만지지 않고 순회만 사용 | 리스트 내부 구조를 리스트 안에 감춤(캡슐화) |
| 빈 리스트의 `remove_front`/`remove_back`은 `None` | maxmemory 처리에서 "더 쫓아낼 키가 없음"은 정상 상황 |
| 이미 빠졌거나 넣은 적 없는 노드는 `DLLError` | 같은 키를 두 번 지우는 식의 버그를 조용히 넘기지 않고 바로 드러내기 위해. 빠진 노드는 `prev`/`next`를 `None`으로 비워 두므로 그 상태로 판별 |
| 중복 검사는 하지 않음 | 넣을 때마다 중복을 찾으면 O(n). 키 중복은 해시맵이 막음 |
| 순회는 다음 노드를 `yield` **전에** 저장 | 바깥에서 방금 받은 노드를 `remove_node`해도(`next`가 `None`이 돼도) 순회가 끝까지 진행됨 |

### 구현하며 겪은 문제

| 증상 | 원인 | 배운 점 |
|---|---|---|
| 정방향 순회는 맞는데 역방향이 비어 있음 | `insert_front`에서 원래 첫 노드의 `prev`를 새 노드로 바꾸지 않음 | 연결은 `next`와 `prev` 두 개라 하나만 빠뜨리기 쉬움. 정방향만 확인하면 이 문제가 보이지 않음 |
| 노드를 넣을 때마다 이전 노드가 사라짐 | 더미인지 확인하려고 `isinstance(self.head, Node)`를 썼는데, `DataNode`도 `Node`의 자식이라 항상 참 | `isinstance`는 자식 클래스까지 포함해서 검사함 |
| `Node()` 생성 시 `AttributeError` | `__init__`에서 `self.prev`처럼 대입 없이 적음 | 대입 없는 `self.x`는 "읽기"라 아직 없는 속성이면 에러 |
| 순회할 때마다 `TypeError` (`Subscripted generics cannot be used with class and instance checks`) | `isinstance(node, DataNode[T])` | `[T]`는 타입 힌트 전용. 실행 중에는 `T`가 기록되지 않아 `isinstance`에 쓸 수 없음 |
| 순회 중 노드를 지우면 첫 노드에서 순회가 끝남 | `yield` 뒤에 `node.next`를 읽는데, 바깥에서 그 노드를 지워 `next`가 `None`이 됨 | 다음 노드는 `yield` 전에 저장 |

---

## Step 2. 해시맵

코드: [`mini_redis/hash_map.py`](mini_redis/hash_map.py)

### 미션에서 쓰이는 곳

- 저장소의 키 → 값 조회 (Step 3): `SET`은 `put`, `GET`은 `get`, `DEL`은 `remove`, `EXISTS`는 `contains`, `KEYS`는 `keys`, `DBSIZE`는 `size`
- `dict`를 쓸 수 없으므로 "키로 O(1)에 찾기"를 이 클래스가 맡음

### 구조

```text
buckets (길이 = capacity 인 list)
  [0] None
  [1] DLL: Entry("a", 1) ⇄ Entry("k4", 3)     ← 같은 인덱스에 온 키들 (체이닝)
  [2] None
  ...
```

| 클래스 | 역할 |
|---|---|
| `Entry(Generic[V])` | `key`(문자열) + `value`(`V`). 체인 노드의 `data`에 들어감 |
| `HashMap(Generic[V])` | `capacity`, `buckets`, `count`를 가진 해시맵 |
| `HashMapError` | 버킷이 만들어지기 전에 내부 메서드를 부르면 내는 예외 |

### 메서드

| 메서드 | 동작 | 시간 |
|---|---|---|
| `put(key, value)` | 저장. 이미 있는 키면 값만 변경 (개수 그대로) | 평균 O(1), 확장하는 호출은 O(n) (분할 상환 O(1)) |
| `get(key)` | 값 반환. 없으면 `None` | 평균 O(1), 최악 O(n) |
| `remove(key)` | 삭제하고 값 반환. 없으면 `None` | 평균 O(1), 최악 O(n) |
| `contains(key)` | 있으면 `True` | 평균 O(1), 최악 O(n) |
| `keys()` | 모든 키를 `list`로 반환 (순서 보장 안 함) | O(n + capacity) |
| `size()` | 저장된 키 개수 | O(1) |

### 설계 결정과 이유

| 결정 | 이유 |
|---|---|
| 키는 문자열만 | 미션의 키는 모두 문자열. 해시 함수를 문자열 하나에 맞춰 직접 설계 |
| 값은 제네릭 `V` | 지금은 문자열이지만, 나중에 LRU 노드·만료 시각을 묶은 객체를 넣어도 해시맵은 그대로 씀 |
| 해시 함수: `value = (value * 31 + ord(문자)) % capacity` | 같은 키는 항상 같은 인덱스(결정적), 글자 순서가 달라도 다른 값(`"ab"` ≠ `"ba"`). 홀수 31을 곱해 capacity가 2의 거듭제곱일 때도 하위 비트만 쓰이는 문제를 줄임 |
| 충돌은 체이닝 (버킷마다 Step 1의 DLL) | 같은 인덱스에 온 키를 줄줄이 담고 순회로 찾음 |
| 초기 capacity 8, 적재율 0.75 **초과** 시 2배 | 체인을 짧게 유지해 평균 O(1). 2배씩 늘리면 옮기는 총량이 2n 미만이라 분할 상환 O(1). 정확히 0.75는 확장 안 함 (6개 → 8, 7개 → 16) |
| 적재율 검사는 삽입 **후** | 덮어쓰기는 개수가 늘지 않으므로 확장하지 않음 |
| 확장 때 모든 키를 다시 배치 | 인덱스 = hash % capacity라 capacity가 바뀌면 같은 키의 인덱스도 바뀜. `Entry` 객체는 새로 만들지 않고 그대로 옮김 |
| 버킷은 처음 쓸 때 DLL 생성 (그 전엔 `None`) | 빈 버킷마다 더미 노드 2개짜리 DLL을 미리 만들지 않아 메모리 절약 |
| 없는 키의 `get`/`remove`는 `None` | `(nil)` 출력은 CLI 쪽 일. 해시맵이 `"(nil)"` 문자열을 반환하면 실제 값 `"(nil)"`과 구분이 안 됨 |
| `remove`는 지운 값을 반환 | `DEL`의 `(integer) 1`/`0`, used_memory 감소 계산, LRU·TTL 구조 정리에 지운 값이 필요 |
| `contains`를 따로 둠 | 값이 `None`일 수 있는 경우 `get`만으로는 "없음"과 구분이 안 됨 |
| 버킷이 없을 때 `_insert`/`_change`는 `HashMapError` | 조용히 `return`하면 데이터가 에러 없이 사라짐. `_make_dll` 호출이 빠지는 버그를 바로 드러내기 위해 |
| `buckets: list[DoublyLinkedList[Entry[V]] \| None]` + 버킷을 지역 변수에 담아 `None` 검사 | 타입 검사기(pyright)는 `self.buckets[index]`처럼 변수 인덱스 접근의 `None` 검사를 기억하지 않음. pyright strict 모드 에러 0개 |

### 해시 분포 측정

[`scripts/measure_hash.py`](scripts/measure_hash.py)로 키 1만 개를 넣고 버킷별 체인 길이를 셌습니다. capacity는 16384입니다. 키 묶음은 두 가지입니다.
- `"user:1"` ~ `"user:10000"`: 접두사가 같고 숫자만 다른 규칙적인 키
- [`scripts/words_10000.txt`](scripts/words_10000.txt): 실제 영어 단어 1만 개
  - 출처: macOS `/usr/share/dict/web2` (Webster's Second International 사전 단어 목록)
  - 고른 조건: 소문자 알파벳만, 3~12글자
  - 첫 글자 a~z별로 390~391개씩 뽑음 (x는 조건에 맞는 단어가 244개뿐이라 전부 사용, 시드 42)

```bash
uv run python -m scripts.measure_hash
```

| 키 / 해시 | 쓰인 버킷 | 빈 버킷 (무작위 기대값 약 8899) | 가장 긴 체인 | 쓰인 버킷 평균 체인 |
|---|---|---|---|---|
| `user:i` / 내 해시 | 6134 | 10250 | 4 | 1.63 |
| `user:i` / 문자 코드 합 | 91 | 16293 | 615 | 109.89 |
| 영어 단어 / 내 해시 | 7494 | **8890** | 6 | 1.33 |
| 영어 단어 / 문자 코드 합 | 883 | 15501 | 42 | 11.33 |

- **영어 단어 + 내 해시**는 빈 버킷 8890개로 무작위 기대값(8899)과 거의 같습니다. 체인 길이별 버킷 수(1: 5434, 2: 1676, 3: 328)도 무작위로 흩뿌렸을 때의 이론값(1: 5432, 2: 1658, 3: 337)과 거의 같습니다.
- **`user:i` + 내 해시**는 빈 버킷이 기대값보다 1350개쯤 많습니다. 해시가 `(접두사 + d₁·31³ + d₂·31² + d₃·31 + d₄) % capacity` 꼴의 선형식이라, 숫자 글자(10가지)만 바뀌는 키는 같은 무늬가 위치만 바뀌어 겹치고 충돌이 몰려서 생깁니다. 그래도 가장 긴 체인이 4라 조회는 평균 O(1)입니다.
- **문자 코드 합**은 글자 순서를 무시하고 값의 범위가 좁아서 두 경우 모두 일부 버킷에 몰립니다. 조회가 체인 길이만큼 느려집니다.
- 빈 버킷 기대값: 버킷 m개에 키 n개를 무작위로 넣으면 약 m × e^(−n/m).

### 구현하며 겪은 문제

| 증상 | 원인 | 배운 점 |
|---|---|---|
| `TypeError: typing.Generic() takes no arguments` | `Generic(V)`처럼 괄호로 씀 | 타입 인자는 대괄호: `Generic[V]` |
| 같은 키를 두 번 넣으면 엔트리가 2개, size 2 | 덮어쓰기 함수의 결과를 무시하고 항상 삽입 | 해시맵이 키 중복을 막아야 함 (DLL은 중복 검사 안 함) |
| 충돌한 키(`"a"`, `"k4"`) 중 뒤쪽 키를 덮어쓰지 못함 | `return False`가 `for` 안에 있어 첫 노드만 확인 | 들여쓰기 한 칸이 "끝까지 찾기"와 "첫 노드만 보기"를 가름. 충돌이 없으면 드러나지 않음 |
| `argument after ** must be a mapping, not Entry` | 확장 때 `**node.data`로 풀어서 넘김 | `**`는 매핑(`dict` 등)에만 쓸 수 있음. `Entry`는 그대로 넘기면 됨 |
| `'DataNode' object is not iterable` | `get`에서 버킷(DLL)을 순회해 나온 노드를 다시 순회 | 버킷 하나가 이미 DLL. 반복을 한 단계 더 들어감 |
| `'generator' object has no attribute 'data'` | `remove`에서 `( ... for ... )`로 노드를 찾으려 함 | 괄호 컴프리헨션은 제너레이터 표현식이라 꺼내 쓰기 전까지 실행되지 않음 |
| 없는 키를 지우면 `UnboundLocalError`, size가 음수 | 삭제·개수 감소 줄이 `if` 밖에 있음 | 찾았을 때만 실행할 코드는 찾은 분기 안에 |
| pyright 에러 11개 | `buckets`에 타입 힌트가 없거나 `\| None` 위치가 틀림 | 힌트 없는 `list`는 검사를 끄는 것과 같음. `X[Y \| None]`과 `X[Y] \| None`은 뜻이 다름 |
