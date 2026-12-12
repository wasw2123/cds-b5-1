# 요구사항 한 장 요약 (치트시트)

> 무엇을 만들어야 하는지 까먹었을 때 이 문서만 보면 된다. 원문은 [mission-original.md](mission-original.md).
> 출력 형식과 에러 문구는 평가 기준이므로 **여기서 그대로 복사해 쓴다** (오타 방지).

---

## 1. 한 줄 요약

**직접 만든 해시맵·이중 연결 리스트·최소 힙으로, LRU(Least Recently Used) 제거와 TTL(Time To Live) 만료를 지원하는 CLI(Command-Line Interface) Key-Value 저장소(Mini Redis)를 파이썬으로 만든다.**

---

## 2. 명령어 10개 + CLI

| 명령 | 성공 출력 | 실패·없음 출력 | 특이사항 |
|---|---|---|---|
| `SET key value` | `OK` | OOM(Out Of Memory) 에러 | 덮어쓰면 기존 TTL 삭제. 성공 시 LRU 갱신. 초과 시 LRU 제거 |
| `GET key` | `"value"` (큰따옴표 포함) | `(nil)` | 성공한 경우에만 LRU 갱신. 만료 키는 삭제 후 `(nil)`, LRU 갱신 없음 |
| `DEL key`(`DEL` = delete) | `(integer) 1` | `(integer) 0` | 데이터·LRU·TTL 구조 모두에서 제거 |
| `EXISTS key` | `(integer) 1` | `(integer) 0` | |
| `DBSIZE`(database size) | `(integer) N` | | 현재 키 개수 |
| `KEYS` | `1. "a"` 줄 단위 번호 목록 | `(empty array)` 등 | 패턴 매칭 없음, 순서 무관 |
| `CONFIG SET maxmemory N`(`CONFIG` = configuration, `maxmemory` = maximum memory) | `OK` | 정수 에러 | N ≥ 0 정수, 0 = 무제한 |
| `INFO memory`(`INFO` = information) | `used_memory:N` / `maxmemory:N` / `evicted_keys:N` | | 3개 항목 최소 포함 |
| `EXPIRE key seconds` | `(integer) 1` | `(integer) 0` (키 없음) / 정수 에러 (seconds가 정수 아님) | seconds ≤ 0이면 즉시 만료 처리 가능(존재하면 삭제 후 1) |
| `TTL key` | `(integer) N` (남은 초) | `(integer) -2` 키 없음 / `(integer) -1` 만료 없음 | |

**CLI**
- 프롬프트: `mini-redis> `
- `exit` 또는 `quit`으로 종료
- 값 파싱: 공백 없는 값 / 큰따옴표로 감싼 값 중 최소 하나 지원 (`"Alice"` 허용)

---

## 3. 출력 형식 4종 (+ 값 문자열·배열)

| 형식 | 예 | 쓰는 곳 |
|---|---|---|
| 상태 문자열 | `OK` | SET, CONFIG SET 성공 |
| 없음 | `(nil)` | GET 실패 |
| 정수 | `(integer) 1` | DEL, EXISTS, DBSIZE, EXPIRE, TTL |
| 에러 | `(error) ...` | 모든 에러 |
| (값 문자열) | `"Alice"` | GET 성공 |
| (배열) | `1. "user:2"` | KEYS |

---

## 4. 에러 문구 (그대로 복사)

```text
(error) ERR unknown command '<cmd>'
(error) ERR wrong number of arguments for '<cmd>' command
(error) ERR value is not an integer or out of range
(error) OOM command not allowed when used_memory > 'maxmemory'
```

실제 Redis(REmote DIctionary Server)의 문구는 조금 다르다 (wrong number는 소문자 `'get'`, OOM은 `used memory`(공백)와 끝 마침표). Redis 문서를 보고 고치지 말고 이 문구를 쓴다.

---

## 5. 메모리 규칙

```text
used_memory = Σ( len(utf8(key)) + len(utf8(value)) )     ← 현재 저장된 모든 키에 대해
```

- 문자 개수가 아니라 **UTF-8(Unicode Transformation Format - 8-bit) 바이트 수**다. (`"가"`는 1글자, 3바이트)
- 노드·포인터·버킷 같은 자료구조 오버헤드는 계산하지 않는다.
- `maxmemory > 0`이고 SET 이후 `used_memory > maxmemory`면, `used_memory ≤ maxmemory`가 될 때까지 **LRU 키부터** 제거한다.
- 제거된 키 수는 `evicted_keys`에 누적한다.
- maxmemory > 0일 때, 단일 엔트리(키+값)가 maxmemory보다 크면 **저장하지 않고** OOM 에러. (maxmemory = 0이면 OOM 검사도 하지 않는다)

---

## 6. TTL 규칙

- 키 기반 명령어는 실행 전에 만료 여부를 먼저 확인한다. 만료된 키는 삭제하고 "없는 키"처럼 처리한다.
- 힙으로 "가장 빨리 만료되는 키"를 빠르게 찾을 수 있어야 한다. 힙 요소는 `(expire_at, key)` 형태.
- lazy deletion 같은 전략은 선택.

**엣지 케이스 최소 규칙 4개 (명시된 규칙)**
1. 만료된 키를 GET하면 먼저 삭제 후 `(nil)`, LRU 갱신 없음
2. SET이 기존 키를 덮어쓰면 TTL 초기화(삭제)
3. 없는 키에 EXPIRE → `(integer) 0`
4. DEL은 데이터·TTL·LRU 모든 구조에서 함께 제거

---

## 7. 자료구조 필수 사양

| 자료구조 | 필수 요소 | 조건 |
|---|---|---|
| 이중 연결 리스트 | 노드 필드 `prev`(previous), `next`, `data` / `insert_front`, `insert_back`, `remove_front`, `remove_back`, `remove_node`, `move_to_front` | 모든 삽입·삭제·이동 O(1) |
| 해시맵 | `put`, `get`, `remove`, `contains`, `keys`, `size` | 해시 함수 직접 설계, 체이닝(이중 연결 리스트 재사용 권장), 로드 팩터 0.75 **초과** 시 버킷 2배 |
| 최소 힙 | `push`, `pop`, `peek`, `size`, `_heapify_up`, `_heapify_down` | `(expire_at, key)` 요소 처리 |

---

## 8. 제약

- [ ] `dict`(dictionary), `set`, `collections` 사용 금지 (+ 취지상 `heapq`(heap queue), `lru_cache`(Least Recently Used cache), 내장 `hash()` 사용 안 함)
- [ ] `list`로 해시맵·캐시 대체 금지 (`in`/`.index()`로 키 검색 금지). 버킷 배열은 고정 길이. 힙 저장소의 `append`/`pop()` 허용 여부는 decisions.md에 기록
- [ ] 해시맵·이중 연결 리스트·힙은 각각 별도 파일
- [ ] 핵심 클래스·함수에 docstring(documentation string) 또는 주석
- [ ] Python 3.8 이상에서 동작
- [ ] 네트워크·파일 저장·복잡 자료형·멀티스레딩 없음

---

## 9. 과제 목표: 끝나면 설명할 수 있어야 하는 것

1. 해시 함수와 체이닝 충돌 해결을 **내 구현 코드를 근거로** 설명
2. 이중 연결 리스트 + 해시맵 조합으로 **O(1) LRU 추적**이 가능한 이유
3. 힙이 **TTL 만료 관리에 적합한** 이유
4. 메모리 제한 환경에서 LRU로 제거하는 **전체 흐름 (used_memory 갱신 포함)**

→ [explanations.md](explanations.md)에 내 말로 써 둔다.

---

## 10. 예시 시나리오 (최종 동작 확인용)

```text
mini-redis> CONFIG SET maxmemory 30
OK
mini-redis> SET user:1 "Alice"
OK
mini-redis> SET user:2 "Bob"
OK
mini-redis> SET user:3 "Charlie"
OK
mini-redis> GET user:1
(nil)
mini-redis> INFO memory
used_memory:22
maxmemory:30
evicted_keys:1
mini-redis> KEYS
1. "user:2"
2. "user:3"
mini-redis> EXPIRE user:2 3
(integer) 1
mini-redis> TTL user:2
(integer) 2
   ... 3초 경과 ...
mini-redis> GET user:2
(nil)
mini-redis> TTL user:2
(integer) -2
mini-redis> CONFIG SET maxmemory abc
(error) ERR value is not an integer or out of range
mini-redis> GET
(error) ERR wrong number of arguments for 'GET' command
mini-redis> HELLO
(error) ERR unknown command 'HELLO'
```

---

## 11. 보너스 과제 (선택, 필수 기능을 마친 뒤)

| 보너스 | 요구 | 가이드 |
|---|---|---|
| 1. 동적 배열 | append / get / set / remove, capacity 2배 확장. 해시맵 버킷·힙 저장소에 적용 가능 | [bonus1](steps/bonus1-dynamic-array.md) |
| 2. 스택/큐/덱 | 개념 조사 → `STACK_QUEUE_DEQUE.md` 문서 | [bonus2](steps/bonus2-stack-queue-deque.md) |
| 3. 이진 트리 | 구현 + 전위/중위/후위/레벨 순회 | [bonus3](steps/bonus3-binary-tree.md) |
| 4. BST(Binary Search Tree) | 삽입/탐색/삭제 + 중위 순회 정렬 결과 | [bonus4](steps/bonus4-bst.md) |
| 5. Pub/Sub(Publish/Subscribe) | `PUBLISH`, `SUBSCRIBE`, 채널 기반 메시징. 연결 리스트를 구독자별 메시지 큐로 | [bonus5](steps/bonus5-pubsub.md) |

- 보너스에도 같은 제약(`dict`/`set`/`collections` 금지, 별도 파일, docstring)이 적용된다.
- 보너스를 넣은 뒤에도 필수 기능 테스트가 모두 통과해야 한다.
- 미션 범위를 넘는 명령·동작은 decisions.md에 설계와 이유를 적는다.
