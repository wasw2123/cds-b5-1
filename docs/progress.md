# 진행 기록

> 작업을 쉬었다 돌아오면 먼저 이 문서의 "지금 위치"를 본다.
> 단계 하나를 마칠 때마다 체크하고, 힌트를 연 기록과 배운 점을 적는다.

## 지금 위치

- 현재 단계: Step 0
- 다음에 할 일:
- 막힌 점:

---

## 단계별 체크리스트

### Step 0. 준비 → [가이드](steps/step0-setup.md)
- [ ] 폴더 구조 결정
- [ ] 실행 명령, 테스트 명령 확인
- [ ] git 저장소 만들고 첫 커밋
- [ ] 3.8 호환 정책 결정 (decisions.md)
- [ ] 테스트 도구 선택 (decisions.md)

### Step 1. 이중 연결 리스트 → [가이드](steps/step1-doubly-linked-list.md)
- [ ] 노드 (`prev`(previous), `next`, `data`)
- [ ] `insert_front`, `insert_back`
- [ ] `remove_front`, `remove_back`
- [ ] `remove_node`, `move_to_front`
- [ ] 테스트 (정방향·역방향 순회 일치 포함)
- [ ] 셀프 체크 질문 답변

### Step 2. 해시맵 → [가이드](steps/step2-hashmap.md)
- [ ] 직접 설계한 해시 함수
- [ ] 체이닝 (`put`, `get`, `remove`, `contains`, `keys`, `size`)
- [ ] 로드 팩터 0.75 초과 시 2배 확장
- [ ] 테스트 (강제 충돌, 확장 경계, 확장 후 전체 조회)
- [ ] 해시 분포 측정 (explanations.md 목표 1용)
- [ ] 셀프 체크 질문 답변

### Step 3. 저장소 + String 명령어 → [가이드](steps/step3-store-and-string-commands.md)
- [ ] SET / GET / DEL(delete) / EXISTS / DBSIZE(database size) / KEYS
- [ ] 출력 형식 (`OK`, `(nil)`, `(integer) N`, `"value"`, 배열)
- [ ] 만료 확인이 들어갈 자리 마련
- [ ] 테스트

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
| | | | |
