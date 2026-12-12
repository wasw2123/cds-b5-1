# Step 9. 보너스 과제 안내

> **미션 리마인더**
> - 보너스는 필수 기능(Step 0~8)을 모두 마친 뒤에 한다. **필수 기능을 깨뜨리면 안 된다.** 보너스를 넣은 뒤에도 Step 1~8의 테스트 전체가 통과해야 한다.
> - 보너스에도 같은 제약이 적용된다: `dict`(dictionary), `set`, `collections` 금지, 자료구조마다 별도 파일, docstring(documentation string).
> - 원문의 보너스 5개
>   1. 동적 배열 직접 구현 (append/get/set/remove, capacity 2배 확장) → 해시맵 버킷 테이블·힙 내부 저장소에 적용 가능
>   2. 스택/큐/덱 조사 → `STACK_QUEUE_DEQUE.md`로 문서화
>   3. 이진 트리 구현 + 전위/중위/후위/레벨 순회
>   4. 이진 탐색 트리(BST, Binary Search Tree) 삽입/탐색/삭제 + 중위 순회 정렬 결과
>   5. `PUBLISH`, `SUBSCRIBE` 명령 추가, 채널 기반 메시징 (연결 리스트를 구독자별 메시지 큐로 재활용 가능)

---

## 보너스 문서

| 보너스 | 문서 | 만드는 것 | 기존 코드와의 연결 |
|---|---|---|---|
| 1 | [bonus1-dynamic-array.md](bonus1-dynamic-array.md) | `DynamicArray` | 힙 저장소, 해시맵 버킷 배열을 교체 |
| 2 | [bonus2-stack-queue-deque.md](bonus2-stack-queue-deque.md) | `STACK_QUEUE_DEQUE.md` 문서 (+ 선택 구현) | 이중 연결 리스트 = 덱, 보너스 3·5의 큐 |
| 3 | [bonus3-binary-tree.md](bonus3-binary-tree.md) | `BinaryTree`, 순회 4종 | 힙 배열 ↔ 트리, 레벨 순회에 큐 사용 |
| 4 | [bonus4-bst.md](bonus4-bst.md) | `BinarySearchTree` | 보너스 3의 노드·순회 재사용, (선택) 정렬된 키 조회 |
| 5 | [bonus5-pubsub.md](bonus5-pubsub.md) | `PUBLISH`, `SUBSCRIBE` (+ 메시지 확인 방법) | 해시맵 + 이중 연결 리스트(큐), Step 5의 상호 참조 패턴 |

## 추천 순서

```text
보너스 1 동적 배열 ──► (힙·해시맵에 적용)

보너스 2 스택/큐/덱 문서 ──► 보너스 3 이진 트리 (레벨 순회에 큐) ──► 보너스 4 BST
      │
      └──(선택: Queue 클래스 재사용)──► 보너스 5 Pub/Sub (구독자별 메시지 큐)
```

- **1을 먼저** 하는 이유: 힙과 해시맵에 바로 적용해 "파이썬 `list`를 어디까지 써도 되나"라는 해석 문제(decisions.md)를 깔끔하게 없앤다.
- **2는 3과 5의 준비**다. 레벨 순회와 Pub/Sub(Publish/Subscribe) 메시지 버퍼가 모두 큐다.
- **4는 3 위에 쌓인다.** 노드 구조와 중위 순회를 그대로 쓴다.
- 시간이 부족하면 1 → 5 순서로 한다. 둘 다 Mini Redis 자체에 적용되는 보너스이고, 2·3·4는 독립 학습 성격이 강하다. 5의 메시지 큐는 보너스 2를 건너뛰어도 Step 1의 이중 연결 리스트로 바로 만들 수 있다.

## 보너스를 시작하기 전에 확인할 것

- [ ] Step 8의 완료 조건을 모두 통과했다
- [ ] 현재 상태를 git에 커밋했다 (보너스 작업이 필수 기능을 깨뜨리면 돌아올 지점)
- [ ] 보너스마다 브랜치를 나누면 리뷰·되돌리기가 쉽다

## 보너스 공통 규칙

- 미션 범위를 넘는 명령·동작(예: Pub/Sub 메시지를 확인하는 명령)을 추가하면 **설계와 이유를 decisions.md에 적는다.**
- 실제 Redis(REmote DIctionary Server)와 다르게 만든 부분은 "왜 다르게 했는지"를 적는다 (예: 네트워크가 없는 CLI(Command-Line Interface)라서).
- 보너스 테스트도 필수 단계와 같은 기준으로 쓴다: 출력뿐 아니라 내부 상태, 경계값 양쪽, 실패 경로, 두 번 실행.
