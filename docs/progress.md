# 진행 기록

> 작업을 쉬었다 돌아오면 먼저 이 문서의 "지금 위치"를 본다.
> 단계 하나를 마칠 때마다 체크하고, 힌트를 연 기록과 배운 점을 적는다.

## 지금 위치

- 현재 단계: Step 3 (저장소 + String 명령어) — 완료(store·commands·formatter·reply 구현, 테스트 93개). store.py: (set/get/delete는 직접 작성, 내부 조회·삭제 함수 `_get_item`/`_remove_item`과 exists·dbsize·keys 연결, docstring 일부는 Claude가 사용자 형식으로 작성. Item은 `value: str`, 키 기반 명령은 모두 `_get_item`을 거침). 정한 것: 명령어 이름은 대소문자 구분 안 함(키·값은 구분), 인자 형태는 미션대로(DEL·EXISTS는 키 1개, KEYS는 인자 없음, 그 밖은 인자 개수 오류), 해시맵 값은 키 하나의 정보를 담는 클래스 객체(지금은 값 필드만, LRU 노드·만료 시각은 Step 5·7에서 기본값 None으로 추가), 응답 종류는 "종류 + 내용" 응답 클래스로 구분(B안), 인자 개수 검사는 명령 계층의 한 곳에서 처리 함수 호출 전에(순서: 명령 이름 → 인자 개수 → store), store 반환값은 set 성공 여부 bool / get 값 또는 None / delete·exists bool / dbsize int / keys list[str]. bool → 1/0 변환은 명령 계층에서 정수 응답을 만들 때. 설계 질문 끝
- 다음에 할 일: Step 3 완료 — 다음 단계는 사용자가 정함. (formatter.py 완료: `formatter(reply) -> str`, 종류별 if 분기, BULK·ARRAY는 큰따옴표, 빈 배열 `(empty array)`, ARRAY 내용이 list가 아니면 TypeError, 마지막 ERROR는 if 없이 처리) (commands.py 완료: `Command` 클래스가 store를 가지고, `execute(토큰 목록) -> Reply`가 명령 표(`HashMap[tuple[int, Callable[..., Reply]]]`, 이름 소문자 → (인자 수, 메서드))에서 찾고 인자 수 확인 후 `func(*args)` 호출. 빈 목록·없는 명령·인자 수 오류는 한국어 ERROR Reply, 에러 문구의 명령 이름은 소문자로 바꾼 이름. 응답 클래스는 `reply.py`) (Step 2 측정값을 explanations.md 목표 1에 정리하는 일 남음)
- 막힌 점: 없음 (자가 진단의 시간 복잡도 부분은 설명 듣고 이해함)
- 마지막 갱신: 2026-12-16 (Claude가 대화 기준으로 갱신, Step 3 완료)

---

## 단계별 체크리스트

### Step 0. 준비 → [가이드](steps/step0-setup.md)
- [x] 폴더 구조 결정 — `mini_redis/` 패키지(하이픈 → 밑줄로 수정), `tests/`
- [x] 실행 명령, 테스트 명령 확인 — 실행 `python -m mini_redis`(`main.py` 삭제), 테스트 `uv run pytest` + `tests/__init__.py` (테스트 1개 `1 passed` 확인은 생략)
- [x] git 저장소 만들고 첫 커밋 — 브랜치·PR 없이 `main`에 커밋하기로 함
- [ ] 3.8 호환 정책 결정 — 보류. 지금은 `requires-python = ">=3.14.11"` (decisions.md는 나중에 Claude가 모아서 기록)
- [x] 테스트 도구 선택 — pytest 9.2.0 (`uv add --dev pytest`)

### Step 1. 이중 연결 리스트 → [가이드](steps/step1-doubly-linked-list.md)
- [x] 노드 (`prev`(previous), `next`, `data`)
- [x] `insert_front`, `insert_back`
- [x] `remove_front`, `remove_back`
- [x] `remove_node`, `move_to_front`
- [x] 테스트 (정방향·역방향 순회 일치 포함) — 29개. `test_insert_front`는 직접 작성, 나머지는 Claude가 작성
- [ ] 셀프 체크 질문 답변 (생략)

### Step 2. 해시맵 → [가이드](steps/step2-hashmap.md)
- [x] 직접 설계한 해시 함수
- [x] 체이닝 (`put`, `get`, `remove`, `contains`, `keys`, `size`)
- [x] 로드 팩터 0.75 초과 시 2배 확장
- [x] 테스트 (강제 충돌, 확장 경계, 확장 후 전체 조회) — 42개. Claude가 작성
- [x] 해시 분포 측정 (explanations.md 목표 1용) — `scripts/measure_hash.py`, Claude가 작성
- [ ] 셀프 체크 질문 답변

### Step 3. 저장소 + String 명령어 → [가이드](steps/step3-store-and-string-commands.md)
- [x] SET / GET / DEL(delete) / EXISTS / DBSIZE(database size) / KEYS
- [x] 출력 형식 (`OK`, `(nil)`, `(integer) N`, `"value"`, 배열)
- [x] 만료 확인이 들어갈 자리 마련 — `Store._get_item`, 삭제는 `_remove_item`
- [x] 테스트 — store 22개, commands 44개, formatter 27개(총 93개). Claude가 작성, 낙천적 테스트 점검 후 보강, 변이 32개 모두 잡음

### Step 4. CLI(Command-Line Interface) → [가이드](steps/step4-cli.md)
- [ ] `mini-redis> ` 프롬프트, `exit`/`quit`
- [ ] 큰따옴표 파싱
- [ ] 에러 문구 (unknown, wrong number + 정수 파싱 함수. OOM(Out Of Memory)은 Step 5)
- [ ] Ctrl+D / Ctrl+C 처리
- [ ] 테스트

### Step 5. 메모리 + LRU(Least Recently Used) → [가이드](steps/step5-memory-and-lru.md)
- [ ] `CONFIG SET maxmemory`(`CONFIG` = configuration, `maxmemory` = maximum memory), `INFO memory`(`INFO` = information)
- [ ] used_memory (UTF-8(Unicode Transformation Format - 8-bit) 바이트)
- [ ] LRU 순서 갱신 (SET, GET 성공)
- [ ] 초과 시 LRU 제거 + `evicted_keys`
- [ ] 단일 엔트리 OOM
- [ ] 테스트 (예시 시나리오 used_memory:22 재현)

### Step 6. 최소 힙 → [가이드](steps/step6-min-heap.md)
- [ ] `push`, `pop`, `peek`, `size`
- [ ] `_heapify_up`, `_heapify_down`
- [ ] `(expire_at, key)` 요소
- [ ] 테스트 (무작위 비교, 힙 속성 검사)

### Step 7. TTL(Time To Live) → [가이드](steps/step7-ttl.md)
- [ ] `EXPIRE`, `TTL`
- [ ] 키 기반 명령 전 만료 확인
- [ ] 엣지 케이스 4개
- [ ] DBSIZE / KEYS에서 만료 키 제외
- [ ] 테스트 (가짜 시계)

### Step 8. 통합 점검 → [가이드](steps/step8-integration.md)
- [ ] 예시 시나리오 전체 재현
- [ ] 금지 사용 검사
- [ ] Python 3.8로 전체 테스트 실행
- [ ] explanations.md 4개 목표 작성
- [ ] 이해도 점검 받기

### Step 9. 보너스 (선택) → [안내](steps/step9-bonus.md)
- [ ] 시작 전: Step 8 완료, 현재 상태 커밋

#### 보너스 1. 동적 배열 → [가이드](steps/bonus1-dynamic-array.md)
- [ ] `append` / `get` / `set` / `remove`, size·capacity 분리
- [ ] capacity 2배 확장 (복사 횟수 < 2n 확인)
- [ ] 범위 밖·음수 인덱스 처리
- [ ] 힙 저장소에 적용 후 Step 6 테스트 통과
- [ ] (선택) 해시맵 버킷 배열에 적용 후 Step 2 테스트 통과

#### 보너스 2. 스택/큐/덱 → [가이드](steps/bonus2-stack-queue-deque.md)
- [ ] `STACK_QUEUE_DEQUE.md` 문서 뼈대의 질문 모두 답
- [ ] 시간 복잡도 실험 1개 이상
- [ ] 이중 연결 리스트 ↔ 덱 대응표
- [ ] (선택) `Stack`, `Queue` 클래스 / 커맨드 히스토리

#### 보너스 3. 이진 트리 → [가이드](steps/bonus3-binary-tree.md)
- [ ] 노드·트리 클래스
- [ ] 전위·중위·후위·레벨 순회
- [ ] 한 순회 이상 재귀 + 반복 두 방식
- [ ] 레벨 순회에 직접 만든 큐 사용
- [ ] 힙 배열 → 트리 → 레벨 순회 = 배열 순서 테스트

#### 보너스 4. BST(Binary Search Tree) → [가이드](steps/bonus4-bst.md)
- [ ] insert / search / delete (자식 0·1·2개, 루트)
- [ ] 중위 순회 = 정렬 결과
- [ ] 무작위 삽입·삭제 비교 테스트 + BST 속성 검사
- [ ] 정렬 입력 vs(versus) 무작위 입력 높이 측정

#### 보너스 5. Pub/Sub(Publish/Subscribe) → [가이드](steps/bonus5-pubsub.md)
- [ ] decisions.md에 새 명령 표와 설계 이유
- [ ] `SUBSCRIBE`, `PUBLISH` (`(integer) N` 수신자 수)
- [ ] 구독자별 메시지 큐, 보낸 순서대로 확인
- [ ] 중복 구독 방지, 키 공간과 분리
- [ ] 기존 Step 1~8 테스트 통과

---

## 힌트 사용 기록

나중에 복습할 약한 부분 목록이 된다.

| 날짜 | 단계 | 연 힌트 | 어디서 막혔나 | 해결 후 배운 점 |
|---|---|---|---|---|
| | | | | |

---

## 배운 점 / 회고

| 날짜 | 단계 | 배운 점 | 다음에 다르게 할 것 |
|---|---|---|---|
| 2026-12-13 | 0 | `python -m 패키지`는 현재 작업 폴더를, `python 경로/파일.py`는 그 파일의 폴더를 `sys.path` 맨 앞에 넣는다. 실행 방식이 import 성공 여부를 정한다 | |
| 2026-12-13 | 0 | 패키지 폴더 이름에 `-`를 쓰면 `python -m`은 되지만 `import` 문은 `SyntaxError`. import할 이름은 식별자 규칙(영문자·숫자·`_`) | |
| 2026-12-13 | 0 | `pytest` 명령은 테스트 파일 위로 `__init__.py`가 없는 첫 폴더를 `sys.path`에 넣는다. `tests/__init__.py`가 있어야 루트가 들어가 `import mini_redis`가 된다 (`python -m pytest`는 없어도 됨) | |
| 2026-12-13 | 0 | `collected 0 items`·`no tests ran`은 에러가 아니어서 놓치기 쉽다. 실행된 테스트 개수를 확인한다 | |
| 2026-12-13 | 0 | 3.13까지는 타입 힌트를 정의 시점에 평가(3.8의 `list[int]` → `TypeError`), 3.14부터는 PEP 649로 나중에 평가 | |
| 2026-12-13 | 1 | 파이썬 `list`는 동적 배열: `append`는 저장된 길이로 끝 위치를 알아 O(1)(분할 상환), `insert(0, x)`는 원소 n개를 한 칸씩 옮겨야 해서 O(n). 비용은 자리 찾기가 아니라 자리 만들기 | |
| 2026-12-13 | 1 | O(n)은 원소 10배 → 시간 약 10배(차이가 아니라 비율), O(1)은 원소 수와 관계없이 단계 수 일정 | |
