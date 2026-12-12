# Step 5. 메모리 관리 + LRU(Least Recently Used) 자동 제거

> **미션 리마인더**
> - 요구사항 4-3
>   - `CONFIG SET maxmemory <bytes>`(`CONFIG` = configuration, `maxmemory` = maximum memory): 0 이상 정수, **0 = 무제한**, 성공 시 `OK`, 정수 아니면 `(error) ERR value is not an integer or out of range`(`ERR` = error)
>   - `INFO memory`(`INFO` = information): 최소 `used_memory:<n>`, `maxmemory:<n>`, `evicted_keys:<n>` 출력
>   - `used_memory = Σ( len(utf8(key)) + len(utf8(value)) )`(`len` = length, `utf8` = Unicode Transformation Format - 8-bit) (자료구조 오버헤드 제외)
>   - `maxmemory > 0`이고 **SET 이후** `used_memory > maxmemory`면 `used_memory ≤ maxmemory`가 될 때까지 **LRU 키부터 제거**, 제거 수는 `evicted_keys`에 누적
>   - **maxmemory > 0일 때, 단일 엔트리(키+값)가 maxmemory보다 크면 저장하지 않고** `(error) OOM command not allowed when used_memory > 'maxmemory'`(`OOM` = Out Of Memory)
> - 요구사항 2: SET 성공, GET 성공 시 LRU 갱신. GET 실패(없음·만료) 시 갱신 없음. DEL(delete)은 LRU 구조에서도 제거.
> - 과제 목표 2: 이중 연결 리스트 + 해시맵으로 **O(1) LRU 추적**이 가능한 이유
> - 과제 목표 4: 메모리 제한 환경에서 LRU로 제거하는 **전체 흐름 (used_memory 갱신 포함)**

---

## 이 단계의 완료 조건

- [ ] used_memory가 UTF-8(Unicode Transformation Format - 8-bit) 바이트 기준으로 계산되고, SET·덮어쓰기·DEL·제거마다 갱신된다
- [ ] SET 성공, GET 성공 때 해당 키가 "가장 최근 사용"이 된다 (O(1))
- [ ] 한도를 넘으면 LRU 키부터 제거되고 `evicted_keys`가 늘어난다
- [ ] 단일 엔트리 OOM일 때 **아무 키도 지워지지 않고** 에러가 나온다
- [ ] 미션 예시를 그대로 넣으면 `used_memory:22`, `evicted_keys:1`이 나온다
- [ ] 모든 연산 뒤 "used_memory = 현재 키들의 바이트 합"이 성립한다 (테스트로 확인)

---

## 사전 지식

### 자가 진단 질문
1. `len("가")`와 `len("가".encode("utf-8"))`는 각각?
2. 캐시 제거 정책 LRU, LFU(Least Frequently Used), FIFO(First In, First Out)의 차이는?
3. 해시맵만 있으면 "가장 오래 안 쓴 키 찾기"가 왜 O(1)이 아닌가?
4. 연결 리스트만 있으면 "키 X를 맨 앞으로"가 왜 O(1)이 아닌가?
5. 미션 예시에서 `used_memory:22`가 나오는 계산을 손으로 할 수 있는가?

### 1) 문자 수 vs(versus) UTF-8 바이트 수
- 파이썬 `str`(string)의 `len()`은 **문자(코드 포인트) 수**다. 미션 공식은 **UTF-8로 인코딩한 바이트 수**를 요구한다.
- UTF-8은 문자마다 1~4바이트를 쓴다: 영문·숫자 1바이트, 한글 3바이트, 이모지 대부분 4바이트.
- `"가".encode("utf-8")`는 바이트열(`bytes`)을 돌려주고, 그 `len()`이 바이트 수다.
- 용어 기원: UTF-8은 Unicode Transformation Format – 8-bit의 약자다. 1992년 켄 톰프슨(Ken Thompson)과 롭 파이크(Rob Pike)가 설계했다. 영문(ASCII, American Standard Code for Information Interchange) 문자는 1바이트 그대로 두어 기존 ASCII 파일과 호환되게 만든 것이 핵심이다.

### 2) 캐시와 제거 정책
- **캐시(cache)**: 자주 쓰는 데이터를 빠른 저장소에 복사해 두는 것. Redis(REmote DIctionary Server)는 메모리에 데이터를 두기 때문에 빠르고, 그래서 캐시로 많이 쓰인다.
  - 용어 기원: 프랑스어 *cacher*(숨기다)에서 왔다. 1960년대 IBM(International Business Machines)이 CPU(Central Processing Unit)와 주기억장치 사이의 고속 버퍼 메모리에 이 이름을 붙이면서 컴퓨터 용어가 되었다.
- **제거(eviction)**: 메모리가 가득 찼을 때 정책에 따라 키를 내보내는 것.
  - 용어 기원: 법률 용어로 "임차인을 퇴거시키는 것"이다.
- 정책 비교

  | 정책 | 무엇을 먼저 내보내나 | 필요한 정보 |
  |---|---|---|
  | FIFO (First In First Out) | 가장 먼저 들어온 것 | 들어온 순서 |
  | LRU (Least Recently Used) | **가장 오래전에 사용된 것** | 마지막 사용 순서 |
  | LFU (Least Frequently Used) | 사용 횟수가 가장 적은 것 | 사용 횟수 |

- 용어 기원: LRU는 운영체제의 가상 메모리에서 "어떤 페이지를 디스크로 내보낼지" 정하는 페이지 교체 알고리즘의 이름에서 왔다.
- 참고: 실제 Redis는 정확한 LRU를 쓰지 않는다. 키마다 마지막 접근 시각만 기록해 두고, 제거할 때 키 몇 개를 무작위로 골라 그중 가장 오래된 것을 내보내는 **근사 LRU**(approximated LRU)를 쓴다 (`maxmemory-samples` 설정). 키마다 리스트 노드와 포인터 2개를 두는 메모리 비용을 아끼기 위해서다. (`maxmemory-samples` 기본값은 5이고, Redis 3.0부터는 후보 풀(eviction pool)을 두어 근사 정확도를 높였다.) 또 이것은 `maxmemory-policy`가 `allkeys-lru`·`volatile-lru`일 때의 이야기다. 기본값 `noeviction`에서는 키를 지우지 않고 쓰기 명령에 OOM 에러를 돌려준다. 이 미션은 정확한 LRU를 구현한다. 둘의 차이를 설명할 수 있으면 좋다.

### 3) 왜 두 자료구조를 조합하는가
- 해시맵: "키 → 무언가"를 평균 O(1)에 찾는다. 그러나 **순서**를 모른다.
- 이중 연결 리스트: 순서를 유지하고, **노드를 알고 있으면** 그 노드를 빼거나 앞으로 옮기는 것이 O(1)이다. 그러나 "키 X의 노드"를 찾으려면 O(n) 탐색이 필요하다.
- 두 구조의 약점이 서로의 강점으로 채워진다. **어떻게 연결하는지**가 이 단계의 핵심이고, 그것이 과제 목표 2의 답이다. (아래 힌트)

### 4) 불변식 (invariant)
- 프로그램이 어떤 연산을 하든 항상 참이어야 하는 조건. 이 단계의 불변식:
  1. `used_memory` = 현재 저장된 모든 키의 (키 바이트 + 값 바이트) 합
  2. 해시맵의 키 개수 = LRU 리스트의 노드 개수
  3. `maxmemory > 0`이면, SET 처리가 끝난 뒤 `used_memory ≤ maxmemory`
- 개발 중에는 이 세 가지를 처음부터 다시 계산해 비교하는 검사 함수를 만들어 테스트에서 매 연산 뒤 부르면, 어느 연산에서 깨졌는지 바로 안다.
- 용어 기원: 수학의 불변량(invariant)에서 왔다. 변환을 가해도 변하지 않는 성질을 뜻한다.

---

## 설계 질문

1. LRU 리스트의 어느 끝을 "가장 최근"으로 할까? (미션 메서드 이름 `move_to_front`가 힌트다.)
2. SET, GET 외에 EXISTS, EXPIRE, TTL(Time To Live)도 "사용"으로 볼까? 미션은 SET·GET만 명시한다. (decisions.md)
3. 덮어쓰기 SET에서 used_memory는 어떻게 바뀌어야 하나?
4. **OOM 검사를 언제 할까?** 저장 전? 저장 후? 제거 반복 후?
5. 기존 키를 덮어쓰는 SET이 OOM이면 기존 값은 그대로 남아야 할까? (decisions.md)
6. 제거 반복 중에 **방금 SET한 키 자신**이 제거될 수 있을까? 단일 엔트리 OOM 검사를 통과했다는 조건에서 증명해 본다.
7. `CONFIG SET maxmemory`로 한도를 현재 사용량보다 낮추면 그 즉시 제거할까? 미션 규칙은 "SET 이후"라고만 말한다. (decisions.md)
8. 키가 제거될 때 함께 갱신해야 하는 것을 모두 적어 본다. (Step 7의 TTL 정보까지)

---

## 힌트

<details>
<summary>힌트 1: 연결의 방향</summary>

GET a가 들어왔을 때 할 일은 "a의 리스트 노드를 맨 앞으로 옮기기"다. Step 1에서 `move_to_front`는 **노드**를 받아야 O(1)이었다. 그렇다면 GET은 a의 노드를 어디서 O(1)에 얻어야 할까?

반대 방향도 생각한다. 제거할 때는 리스트 끝 노드를 뺀다. 그다음 해시맵에서도 그 키를 지워야 한다. 그러려면 리스트 노드가 무엇을 알고 있어야 할까?
</details>

<details>
<summary>힌트 2: 연결 방법</summary>

- 해시맵의 값(Step 3에서 만든 엔트리 객체)이 **그 키의 LRU 리스트 노드 참조**를 들고 있게 한다. 그러면 키 → 노드가 O(1)이다.
- LRU 리스트 노드의 `data`에는 **키**를 넣는다. 그러면 리스트 끝 노드 → 키 → 해시맵 삭제가 O(1)이다.
- 이렇게 서로를 가리키므로 한쪽만 갱신하고 다른 쪽을 빠뜨리면 불변식이 깨진다. Step 3에서 만든 "키를 지우는 내부 함수 하나"가 해시맵·리스트·used_memory를 **항상 함께** 정리하게 만든다. DEL, LRU 제거, (Step 7) 만료가 모두 그 함수를 쓴다.
</details>

<details>
<summary>힌트 3: SET 처리 순서 맞추기</summary>

아래는 SET 한 번에 필요한 일들을 **순서를 섞어** 놓은 것이다. 올바른 순서로 배열하고, 각 순서를 고른 이유를 decisions.md에 적는다. (필요 없는 단계는 없다. 덮어쓰기와 새 키에서 하는 일이 다른 단계가 있다.)

- (가) maxmemory > 0이고 used_memory > maxmemory인 동안, LRU 쪽 끝의 키를 제거하고 evicted_keys + 1
- (나) 새 엔트리의 크기(키 바이트 + 값 바이트)를 계산
- (다) 해당 키의 노드를 리스트의 "최근" 쪽으로 이동 (새 키면 새 노드 삽입)
- (라) maxmemory > 0이고 새 엔트리 크기 > maxmemory면 OOM 에러를 내고 끝
- (마) 해시맵에 저장 또는 값 교체, used_memory 갱신 (덮어쓰기면 옛 값 크기를 빼고 새 값 크기를 더함)
- (바) 기존 TTL 삭제 (Step 7)
- (사) `OK` 반환

순서를 정한 뒤 스스로 검증: maxmemory 30에서 `SET user:1 "Alice"`, `SET user:2 "Bob"` 다음에 키+값이 31바이트인 SET(예: 키 `big` + 값 28글자)을 한다고 하자. **(라)를 (가) 뒤로 옮기면** 어떤 키들이 사라지는지 시뮬레이션해 본다. (미션 예시 그대로는 단일 엔트리 초과가 없어 차이가 보이지 않는다.) 그 결과가 "저장하지 않고 에러를 출력한다"는 규칙과 맞는가?
</details>

<details>
<summary>계산 연습: 미션 예시의 used_memory:22 (먼저 직접 계산한 뒤 연다)</summary>

| 단계 | 키 바이트 | 값 바이트 | 엔트리 | used_memory | 비고 |
|---|---|---|---|---|---|
| SET user:1 "Alice" | 6 | 5 | 11 | 11 | |
| SET user:2 "Bob" | 6 | 3 | 9 | 20 | |
| SET user:3 "Charlie" | 6 | 7 | 13 | 33 | 33 > 30 → 제거 시작 |
| user:1 제거 | | | -11 | 22 | 22 ≤ 30 → 멈춤, evicted_keys = 1 |

따옴표를 값에 포함했다면 "Alice"가 7바이트가 되어 숫자가 달라진다. 내 구현이 22를 내지 못하면 파서가 따옴표를 떼는지부터 확인한다.
</details>

---

## 흔한 실수

- `len(value)`로 문자 수를 세서 한글·이모지에서 used_memory가 틀린다.
- 덮어쓰기 SET에서 옛 값 크기를 빼지 않아 used_memory가 계속 늘어난다.
- OOM 검사를 제거 반복 뒤에 해서, 에러를 내기 전에 다른 키들을 다 지워 버린다.
- GET이 실패(없는 키)했는데 LRU 갱신을 시도하다 `None`에서 에러가 난다.
- 제거할 때 리스트에서만 빼고 해시맵에서는 안 지운다 (또는 반대). used_memory 감소도 빠뜨린다.
- DEL로 지운 키를 `evicted_keys`에 센다. (evicted_keys는 **LRU 제거**만 센다.)
- `maxmemory = 0`(무제한)일 때도 제거 반복에 들어가 모든 키를 지운다 (`used_memory > 0`이 항상 참이므로).
- `maxmemory = 0`일 때도 "엔트리 크기 > maxmemory" OOM 검사를 해서 모든 SET이 OOM이 된다.
- 음수 maxmemory를 그대로 받아들인다.

---

## 스스로 테스트할 것

출력만 보지 말고 **내부 상태(남은 키 목록, used_memory, evicted_keys)까지** 검증한다.

- **미션 예시 재현**: maxmemory 30 → user:1, 2, 3 SET → `GET user:1`은 `(nil)`, INFO는 22 / 30 / 1, KEYS는 user:2와 user:3
- **GET이 순서를 바꾸는지**: maxmemory를 키 2개만 들어갈 크기로 설정 → SET a, SET b → GET a → SET c → **b가 제거**되고 a, c가 남는다. (GET a를 빼면 a가 제거되어야 한다. 두 경우를 모두 테스트해야 "GET이 LRU를 갱신한다"를 증명한다.)
- **덮어쓰기와 used_memory**: SET a 12345 → SET a 1 → used_memory가 2 (키 1 + 값 1)
- **한글 바이트**: SET 가 나 → used_memory 6
- **단일 엔트리 OOM**: maxmemory 10, 키 몇 개 저장 → 크기 11 이상인 SET → OOM 에러, **기존 키가 하나도 안 지워졌고** used_memory·evicted_keys 그대로
- **덮어쓰기 OOM**: decisions.md에 정한 대로 기존 값이 남는지, 그리고 그 키의 LRU 위치가 바뀌지 않았는지 (실패한 SET은 LRU 갱신 대상이 아니다)
- **무제한**: maxmemory 0 → 큰 값 여러 개 SET → 제거 없음, evicted_keys 0
- **누적**: 여러 번 제거가 일어나면 evicted_keys가 누적되는지
- **CONFIG 에러**: `CONFIG SET maxmemory abc` → 정수 에러, maxmemory 값이 바뀌지 않았는지
- **불변식**: 위 모든 테스트에서 매 명령 뒤 불변식 검사 함수 통과

---

## 이해도 셀프 체크

- [ ] 해시맵과 리스트가 서로 무엇을 가리키는지 그림으로 그리고, GET 한 번에 바뀌는 참조를 짚을 수 있다 (목표 2)
- [ ] SET 처리 순서를 처음부터 끝까지 말하고, OOM 검사 위치의 이유를 설명할 수 있다 (목표 4)
- [ ] 방금 SET한 키가 제거 반복에서 지워지지 않는 이유를 설명할 수 있다
- [ ] 실제 Redis의 근사 LRU와 내 정확한 LRU의 차이와 트레이드오프를 말할 수 있다

→ [explanations.md](../explanations.md)의 목표 2, 4를 지금 써 둔다.

다음 단계: [Step 6. 최소 힙](step6-min-heap.md)
