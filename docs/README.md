# Mini Redis 학습 가이드

"정보를 엄청 빠르게 찾아주는 작은 저장소 만들기" 미션을 혼자 공부하며 구현하기 위한 안내서다.
**정답 코드는 없다.** 단계별 목표, 사전 지식, 설계 질문, 접혀 있는 단계형 힌트, 흔한 실수, 스스로 확인할 질문만 있다.
약어는 문서마다 처음 나올 때 `TTL(Time To Live)`처럼 원래 이름을 붙였다. 전체 목록은 [glossary.md](glossary.md)의 "약어 풀이".

---

## 1. 문서 지도

| 문서 | 언제 보나 |
|---|---|
| [mission-original.md](mission-original.md) | 미션 원문. 해석이 헷갈릴 때 최종 기준 |
| [00-cheatsheet.md](00-cheatsheet.md) | **무엇을 만들어야 하는지 까먹었을 때.** 명령어·출력 형식·에러 문구·제약을 한 장에 정리 |
| [progress.md](progress.md) | 지금 어디까지 했는지, 힌트를 몇 단계까지 열었는지 기록 |
| [decisions.md](decisions.md) | 미션이 정하지 않은 부분을 내가 어떻게 정했는지 기록 |
| [explanations.md](explanations.md) | 과제 목표 4개를 내 말로 설명하는 노트 (평가 대비) |
| [glossary.md](glossary.md) | 용어집. 정의와 이름의 기원, 맨 앞에 약어 풀이 |
| [beginner-tips.md](beginner-tips.md) | 초보 개발자가 알면 좋은 습관·파이썬 함정 |
| [steps/](steps/) | 단계별 가이드 (아래 로드맵) |

---

## 2. 단계 로드맵

```text
Step 0  준비 (환경·폴더 구조·테스트 방법)
  │
Step 1  이중 연결 리스트 ───────────────┐  (해시맵 체이닝, LRU 순서에 재사용)
  │                                      │
Step 2  해시맵 (체이닝) ◄────────────────┘
  │
Step 3  저장소 엔진 + String 명령어 6개 (LRU/TTL 없이)
  │
Step 4  CLI: REPL · 따옴표 파싱 · 에러 표준
  │
Step 5  메모리 관리 + LRU 자동 제거   ← 해시맵 + 이중 연결 리스트 조합
  │
Step 6  최소 힙
  │
Step 7  TTL (EXPIRE / TTL)            ← 힙 + 해시맵 조합
  │
Step 8  통합 점검 + 과제 목표 설명 연습
  │
Step 9  (선택) 보너스 과제 5개
          1 동적 배열 → 2 스택/큐/덱 문서 → 3 이진 트리 → 4 BST
          5 Pub/Sub (1 다음 바로 해도 됨)
```

| 단계 | 문서 | 만드는 것 | 미션 요구사항 | 과제 목표 |
|---|---|---|---|---|
| 0 | [step0-setup.md](steps/step0-setup.md) | 폴더 구조, 실행·테스트 명령 | 6. 개발 환경, 7. 제약 | - |
| 1 | [step1-doubly-linked-list.md](steps/step1-doubly-linked-list.md) | `DoublyLinkedList` | 4-1 이중 연결 리스트 | 목표 2의 바탕 |
| 2 | [step2-hashmap.md](steps/step2-hashmap.md) | `HashMap` | 4-1 해시맵 | 목표 1 |
| 3 | [step3-store-and-string-commands.md](steps/step3-store-and-string-commands.md) | 저장소, SET/GET/DEL(delete)/EXISTS/DBSIZE(database size)/KEYS | 4-2 | - |
| 4 | [step4-cli.md](steps/step4-cli.md) | REPL(Read-Eval-Print Loop), 파서, 에러 출력 | 4-5 | - |
| 5 | [step5-memory-and-lru.md](steps/step5-memory-and-lru.md) | CONFIG(configuration) SET, INFO(information) memory, LRU(Least Recently Used) 제거 | 4-3 | 목표 2, 4 |
| 6 | [step6-min-heap.md](steps/step6-min-heap.md) | `MinHeap` | 4-1 힙 | 목표 3의 바탕 |
| 7 | [step7-ttl.md](steps/step7-ttl.md) | EXPIRE, TTL(Time To Live), 만료 처리 | 4-4 | 목표 3 |
| 8 | [step8-integration.md](steps/step8-integration.md) | 예시 재현, 최종 점검 | 전체 | 1~4 |
| 9 | [step9-bonus.md](steps/step9-bonus.md) | 보너스 안내 (순서·공통 규칙) | 5. 보너스 | - |
| 9-1 | [bonus1-dynamic-array.md](steps/bonus1-dynamic-array.md) | `DynamicArray` → 힙·해시맵에 적용 | 보너스 1 | 분할 상환 복습 |
| 9-2 | [bonus2-stack-queue-deque.md](steps/bonus2-stack-queue-deque.md) | `STACK_QUEUE_DEQUE.md` | 보너스 2 | - |
| 9-3 | [bonus3-binary-tree.md](steps/bonus3-binary-tree.md) | 이진 트리, 순회 4종 | 보너스 3 | 목표 3 보강 |
| 9-4 | [bonus4-bst.md](steps/bonus4-bst.md) | `BinarySearchTree` | 보너스 4 | - |
| 9-5 | [bonus5-pubsub.md](steps/bonus5-pubsub.md) | `PUBLISH`, `SUBSCRIBE` | 보너스 5 | 목표 2 패턴 재사용 |

### 왜 이 순서인가

- 이중 연결 리스트는 다른 어떤 것에도 의존하지 않고, 해시맵(체이닝)과 LRU가 둘 다 이것을 쓴다. 그래서 가장 먼저 만든다.
- 해시맵이 있어야 "키 → 값" 저장소를 만들 수 있다.
- 명령어 로직(Step 3)을 먼저 만들고 CLI(Command-Line Interface, Step 4)를 붙이면, 로직은 문자열 입출력 없이 테스트하고 CLI는 따로 테스트할 수 있다.
- 힙은 TTL 바로 앞에 만든다. 미션 문서에서는 자료구조를 한꺼번에 나열하지만, 쓰기 직전에 만들어야 "왜 힙이 필요한지"가 기억에 남는다.

---

## 3. 단계 문서 읽는 법

모든 단계 문서는 같은 순서로 되어 있다.

1. **미션 리마인더**: 이 단계가 미션의 어느 요구사항인지, 지켜야 할 규칙 원문 요약. 단계 중간에 길을 잃으면 여기로 돌아온다.
2. **이 단계의 완료 조건**: 체크리스트. 다 체크되면 다음 단계로 간다.
3. **사전 지식**: 처음에 있는 "자가 진단 질문"에 막힘없이 답할 수 있으면 그 항목은 건너뛴다. 막히면 읽는다.
4. **설계 질문**: 코드를 쓰기 전에 스스로 답을 정한다. 미션이 정하지 않은 질문은 [decisions.md](decisions.md)에 적는다.
5. **힌트**: 접혀 있다. 아래 "힌트 사용 규칙"대로 연다.
6. **흔한 실수**: 구현을 마친 뒤 하나씩 대조한다.
7. **스스로 테스트할 것**: 테스트 케이스 아이디어. 코드가 아니라 "입력 → 기대 결과·기대 상태"로만 적혀 있다.
8. **이해도 셀프 체크**: 다음 단계로 넘어가기 전에 소리 내어(또는 글로) 답해 본다.

---

## 4. 힌트 사용 규칙

| 힌트 | 내용 | 열기 전에 |
|---|---|---|
| 힌트 1 | 방향. 무엇을 생각해야 하는지 질문 형태 | 15분 이상 스스로 고민 |
| 힌트 2 | 구체적 방법. 개념 이름이나 기법 이름 | 힌트 1을 본 뒤 15분 이상 시도 |
| 힌트 3 | 설계 수준 (흐름·구조). 코드는 없음 | 힌트 2로 시도한 코드가 있는 상태 |

- 힌트를 연 단계는 [progress.md](progress.md)에 적는다. 나중에 복습할 약한 부분 목록이 된다.
- 힌트 3까지 보고도 막히면, 막힌 지점을 한 문장으로 적고 AI(Artificial Intelligence)나 동료에게 묻는다 (아래 5절).

---

## 5. AI에게 도움받는 법 (정답이 새지 않게)

정답 코드를 받으면 이 미션의 목적(직접 구현해 보며 이해)이 사라진다. 이렇게 묻는다.

- 막혔을 때: `step2 힌트 2까지 봤는데 resize 후 키를 못 찾아. 정답 코드 말고 질문으로 이끌어 줘.`
- 버그를 찾을 때: `이 코드에서 버그 위치(줄)만 알려 줘. 고친 코드는 주지 마.`
- 개념을 모를 때: `체이닝을 선행 지식부터 설명해 줘. 비유 말고 정확한 용어로.`
- 단계를 마쳤을 때: `step5 이해도 점검해 줘.` → 대화형으로 질문을 받고, 모르는 개념만 선행 지식부터 설명받는다.
- 설명 연습: `explanations.md의 목표 2 설명을 읽고 틀린 부분과 빠진 부분만 짚어 줘.`

---

## 6. 모든 단계에 공통으로 적용되는 규칙

이 네 가지는 어느 단계에서든 깨면 미션 위반이다. 단계마다 다시 적어 두었지만 여기가 원본이다.

1. `dict`(dictionary), `set`, `collections`를 쓰지 않는다. `heapq`(heap queue), `functools.lru_cache`(`functools` = function tools, `lru_cache` = Least Recently Used cache), 내장 `hash()`도 미션 취지상 쓰지 않는다.
   - 파이썬 `list`는 `dict`·`set`을 대신하지 않는 범위에서만 쓴다. 해시맵 버킷 배열은 길이를 고정하고 인덱스로만 접근한다. 힙 저장소의 끝 추가·삭제(`append`/`pop()`)와 `keys()` 결과 반환용 `list`는 미션 문구 "고정 길이 배열"을 어떻게 해석하느냐의 문제이므로, 허용 여부와 이유를 [decisions.md](decisions.md)에 적는다 (엄격하게 하려면 보너스 1의 동적 배열로 바꾼다). `in`으로 키 찾기, `.index()`로 위치 찾기는 금지.
2. 해시맵·이중 연결 리스트·힙은 각각 별도 파일(모듈)로 분리한다.
3. 핵심 클래스·함수에는 docstring(documentation string)이나 주석을 단다.
4. 네트워크, 파일 저장(영속성), List/Set/Sorted Set 자료형, 멀티스레딩은 만들지 않는다.
