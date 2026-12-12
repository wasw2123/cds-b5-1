# Step 8. 통합 점검 + 과제 목표 설명 연습

> **미션 리마인더**
> - 최종 결과물: 명령어 10개(SET, GET, DEL(delete), EXISTS, DBSIZE(database size), KEYS, CONFIG(configuration) SET maxmemory(maximum memory), INFO(information) memory, EXPIRE, TTL(Time To Live)) + REPL(Read-Eval-Print Loop)이 정상 동작하는 Mini Redis 1개
> - 평가: "실제 실행 예시는 달라도 되지만, 평가를 위해 **최대한 이해하기 쉬운 형태로** 개발한다."
> - 과제 목표 4개를 **스스로 설명**할 수 있어야 한다.
> - 전체 요구사항: [00-cheatsheet.md](../00-cheatsheet.md)

---

## 이 단계의 완료 조건

- [ ] 미션 예시 시나리오가 그대로 재현된다
- [ ] 치트시트 8절(제약) 체크리스트를 모두 통과한다
- [ ] Python 3.8에서 실행해 봤다 (또는 3.8에서 안 되는 문법이 없음을 확인했다)
- [ ] [explanations.md](../explanations.md)의 목표 4개를 모두 썼다
- [ ] 이해도 점검을 받고, 보완할 개념을 progress.md에 적었다

---

## 1. 예시 시나리오 재현

- [00-cheatsheet.md](../00-cheatsheet.md) 10절의 입력을 그대로 넣는다.
- "3초 경과"는 실제로 기다려 한 번 확인하고, 자동 테스트에서는 Step 7의 가짜 시계로 확인한다.
- 출력이 다르면 차이를 한 줄씩 비교한다. 특히 따옴표, 공백, `(integer)` 뒤 공백, 에러 문구.

## 2. 제약 위반 검사

내가 쓴 코드에서 금지된 것을 썼는지 검색한다. 결과가 나오면 하나씩 열어 보고 판단한다 (주석·문자열 속 단어는 괜찮다).

```bash
grep -rnE '\bdict\b|\bset\(|frozenset|collections|heapq|lru_cache|\bhash\(' mini_redis/
```

```bash
grep -rn '{' mini_redis/
```

- 두 번째 명령은 중괄호가 있는 줄을 모두 찾는다. `dict`(dictionary)·`set` 리터럴(`{}`, `{"a": 1}`, `{1, 2}`)과 컴프리헨션은 `return` 문이나 함수 인자 안에도 올 수 있어서 대입문만 찾으면 놓친다. f-string(formatted string literal)·docstring(documentation string)의 중괄호는 눈으로 걸러 낸다.
- `list`를 `in`이나 `.index()`로 키 검색에 쓰고 있지 않은지도 확인한다.
- 각 자료구조가 별도 파일인지, 핵심 클래스·함수에 docstring이 있는지 확인한다.

## 3. 불변식 종합 점검

긴 무작위 명령 시퀀스(SET/GET/DEL/EXPIRE/시계 이동/CONFIG SET을 섞어 수천 번)를 실행하면서 매 명령 뒤에 다음을 검사하는 테스트를 하나 만들어 본다.

1. used_memory = 현재 키들의 바이트 합 (처음부터 다시 계산한 값과 비교)
2. 해시맵 키 개수 = LRU(Least Recently Used) 리스트 노드 개수 = DBSIZE 결과
3. maxmemory > 0이면 SET 직후 used_memory ≤ maxmemory (CONFIG SET으로 한도를 낮출 때 즉시 제거하기로 정했다면 CONFIG SET 직후에도)
4. 만료 시각이 지난 키가 KEYS에 없음
5. LRU 리스트를 앞→뒤, 뒤→앞으로 순회한 결과가 서로 뒤집은 관계

이런 테스트를 **속성 기반 테스트**(property-based testing)라 한다. 개별 입력·출력 대신 "어떤 입력에서도 성립해야 하는 성질"을 검사한다. 사람이 미처 생각하지 못한 순서의 버그를 잡는다.

## 4. 성능 실측 (선택, 설명할 때 근거가 된다)

`time.perf_counter()`(`perf_counter` = performance counter)로 키 1,000 / 10,000 / 100,000개 상태에서 다음을 각각 1만 번 실행한 시간을 잰다.

| 연산 | 기대 | 1,000 | 10,000 | 100,000 |
|---|---|---|---|---|
| GET (있는 키) | 거의 일정 (O(1)) | | | |
| SET (새 키, 제거 없음) | 거의 일정 (분할 상환 O(1)) | | | |
| SET (매번 제거 발생) | 거의 일정 | | | |
| EXPIRE | 거의 일정 ~ 천천히 증가 (상한 O(log n)) | | | |

기대보다 빠르게 늘면 어딘가에 반복문이 숨어 있다는 뜻이다. (같은 seconds로 EXPIRE를 연달아 걸면 새 항목이 늘 가장 크므로 sift up이 바로 멈춘다. O(log n)은 상한이다.)

## 5. 3.8 호환 확인

[Step 0](step0-setup.md)의 표에 있는 문법을 검색하거나, 3.8 인터프리터로 테스트를 실행한다.

## 6. 코드 읽기 쉬움 점검 (평가 기준: "이해하기 쉬운 형태")

- [ ] 파일 이름만 보고 역할을 알 수 있다
- [ ] 함수 하나가 한 가지 일만 한다 (SET 처리 함수가 너무 길면 단계별 내부 함수로 나눈다)
- [ ] docstring에 "무엇을 하는지"와 "시간 복잡도"가 적혀 있다
- [ ] 이상한 숫자(매직 넘버) 대신 이름 있는 상수 (`LOAD_FACTOR_LIMIT = 0.75`)
- [ ] 미션이 정하지 않은 동작은 decisions.md에 근거가 있다
- [ ] 프로젝트 루트 README에 실행 방법, 테스트 방법, 구조 설명이 있다 (직접 작성)

## 7. 설명 연습

1. [explanations.md](../explanations.md)의 목표 1~4를 코드를 보면서 쓴다.
2. 코드를 보지 않고 목표마다 2분 안에 말로 설명해 본다. 막히는 곳이 아직 이해가 덜 된 곳이다.
3. AI(Artificial Intelligence)에게 이해도 점검을 받는다: `mini redis 프로젝트 이해도 점검해 줘`
4. 점검에서 보완이 필요하다고 나온 개념을 progress.md에 적고, 해당 단계 문서의 사전 지식을 다시 읽는다.

---

## 이해도 셀프 체크 (최종)

- [ ] 목표 1: 해시 함수 계산식과 체이닝 구조를 내 코드 줄을 짚으며 설명할 수 있다
- [ ] 목표 2: 해시맵 ↔ 리스트 노드의 상호 참조로 O(1) LRU가 되는 이유를 설명할 수 있다
- [ ] 목표 3: 힙의 peek O(1), push/pop O(log n)과 "맨 위가 미래면 멈춤"으로 TTL 관리가 효율적인 이유를 설명할 수 있다
- [ ] 목표 4: SET 한 번의 전체 흐름과 used_memory 갱신 지점을 순서대로 말할 수 있다

다음 (선택): [Step 9. 보너스](step9-bonus.md)
