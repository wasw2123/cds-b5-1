# Step 0. 준비: 환경 · 폴더 구조 · 테스트 방법

> **미션 리마인더**
> - 최종 결과물: 직접 만든 해시맵·이중 연결 리스트·최소 힙 위에서 동작하는 CLI(Command-Line Interface) Mini Redis (명령어 10개 + REPL(Read-Eval-Print Loop))
> - 개발 환경: **Python 3.8 이상** (내 컴퓨터의 파이썬이 더 최신이어도 3.8에서 돌아가야 한다)
> - 구조 제약: 해시맵·이중 연결 리스트·힙은 **각각 별도 파일**, 핵심 클래스·함수에 **docstring(documentation string)**
> - 금지: `dict`(dictionary), `set`, `collections` (+ 취지상 `heapq`(heap queue), `lru_cache`(Least Recently Used cache), 내장 `hash()`)
> - 전체 요약: [00-cheatsheet.md](../00-cheatsheet.md)

---

## 이 단계의 완료 조건

- [ ] 폴더 구조를 정했다 (파일별 역할을 한 줄씩 말할 수 있다)
- [ ] 프로그램 실행 명령과 테스트 실행 명령을 정했고, 빈 테스트 하나가 실행된다
- [ ] git 저장소를 만들고 첫 커밋을 했다
- [ ] 3.8 호환 정책과 테스트 도구 선택을 [decisions.md](../decisions.md)에 적었다

---

## 사전 지식

### 자가 진단 질문
아래에 막힘없이 답할 수 있으면 사전 지식은 건너뛴다.
1. `python -m mini_redis`와 `python mini_redis/cli.py`는 무엇이 다른가?
2. `if __name__ == "__main__":`은 언제 참인가?
3. `list[int]`(`int` = integer)라는 타입 힌트를 Python 3.8에서 쓰면 어떻게 되는가?
4. 테스트 파일이 `tests/` 폴더에 있을 때 `mini_redis` 패키지를 import하려면 어디에서 테스트를 실행해야 하는가?

### 1) 모듈과 패키지
- **모듈(module)**: `.py` 파일 하나. `import doubly_linked_list`처럼 불러온다.
- **패키지(package)**: 모듈을 모은 폴더. `__init__.py`(`__init__` = initialize) 파일이 있으면 일반 패키지(regular package)로 인식된다.
- `python -m 패키지명`은 그 패키지 안의 `__main__.py`를 실행한다. 이때 현재 폴더가 import 경로(`sys.path`(`sys` = system))에 들어가므로 `from mini_redis.hash_map import HashMap` 같은 절대 import가 동작한다.
- `python 경로/파일.py`로 실행하면 **그 파일이 있는 폴더**가 import 경로에 들어간다. 그래서 패키지 안의 파일을 직접 실행하면 import 에러가 나기 쉽다.

### 2) `if __name__ == "__main__":`
- 파이썬은 실행 중인 모듈의 `__name__`에 문자열을 넣는다. 직접 실행된 파일이면 `"__main__"`, import된 파일이면 모듈 이름이 들어간다.
- 그래서 이 조건 아래 코드는 "직접 실행할 때만" 돈다. REPL 시작 코드를 여기에 두면, 테스트에서 import할 때 REPL이 멋대로 켜지지 않는다.

### 3) Python 3.8 호환
내 컴퓨터 파이썬은 더 최신일 수 있다 (`python3 --version`으로 확인). 최신 기능을 쓰면 내 컴퓨터에서는 되는데 3.8에서는 에러가 난다. 에러가 나는 시점이 기능마다 다르다.
- `match`, `class Node[T]:`: 파일을 읽는 순간 `SyntaxError`
- `list[int]`, `int | None`: 함수·클래스를 정의하는 시점에 `TypeError` (3.13까지는 타입 힌트도 정의할 때 평가되기 때문. 3.14부터는 PEP 649에 따라 타입 힌트를 처음 꺼내 쓸 때 평가하므로, 3.14 개발 환경에서는 타입 힌트 실수가 정의 시점에 드러나지 않는다)
- `str.removeprefix()`(`str` = string): 그 줄이 실행될 때 `AttributeError`
- `typing.Self`: import할 때 `ImportError`

실행될 때만 터지는 것은 테스트가 그 줄을 지나가야 발견된다.

| 쓰지 말 것 (3.8에서 안 됨) | 도입 버전 | 3.8에서 대신 쓸 것 |
|---|---|---|
| `list[int]`, `tuple[int, str]` (타입 힌트 포함. `from __future__ import annotations` 없이 매개변수·반환값 주석에 써도 정의 시점에 `TypeError`) | 3.9 | `typing.List[int]`, `typing.Tuple[int, str]` |
| `int \| None` | 3.10 | `typing.Optional[int]` |
| `match` 문 | 3.10 | `if` / `elif`(else if) |
| `str.removeprefix()` | 3.9 | 슬라이싱 |
| `@dataclass(slots=True)` | 3.10 | `__slots__` 직접 선언 |
| `class Node[T]:` 제네릭 문법 | 3.12 | `typing.Generic[T]`, `TypeVar`(Type Variable) |
| `typing.Self` | 3.11 | 문자열 주석 `"Node"` |

- 3.8에서도 되는 것: 바다코끼리 연산자 `:=`, f-string(formatted string literal)의 `=` (`f"{x=}"`), 위치 전용 매개변수 `/`.
- 참고: 파일 맨 위에 `from __future__ import annotations`를 쓰면 **타입 힌트 위치에서만** `list[int]`, `int | None`을 3.8에서도 쓸 수 있다 (주석을 실행하지 않고 문자열로 보관하기 때문). 타입 힌트가 아닌 실행 코드에서는 여전히 안 된다. 타입 별칭(`Bucket = list[Node]`), `cast()`, `isinstance()`의 인자는 실행 코드라서 여기에 해당하지 않는다.
- 가장 확실한 확인은 3.8 인터프리터로 실제 실행해 보는 것이다 (`uv`, `pyenv`(Python environment) 같은 버전 관리 도구로 설치 가능). 최소한 마지막 단계(Step 8)에서는 한 번 해 본다.

### 4) 타입 힌트
- 이 미션은 "어떤 값이든 담는 자료구조"를 만든다. 이때 `Any`로 대충 넘기지 말고 **타입 변수와 제네릭**(`TypeVar`, `Generic`)으로 "넣은 타입이 그대로 나온다"를 표현할 수 있다. 예: `DoublyLinkedList[str]`, `HashMap[str, Entry]`.
- 본인 규칙: 타입 힌트에 `Any`와 타입 없는 `dict`를 쓰지 않는다. 담는 값의 타입을 모르면 `TypeVar`, 정말 아무 객체나 받는다면 `object`를 쓴다.

### 5) 테스트 도구
- `unittest`: 표준 라이브러리. 설치가 필요 없다. `python -m unittest discover -s tests -v`로 `tests/` 아래 `test_*.py`를 모두 실행한다.
- `pytest`: 외부 패키지. 설치가 필요하지만 `assert` 한 줄로 쓰는 등 문법이 짧다. 설치하려면 가상환경(`python3 -m venv .venv`(`venv` = virtual environment))을 먼저 만든다. 시스템 파이썬에 바로 `pip install`(`pip` = Pip Installs Packages)하면 막히는 경우가 있다 (PEP(Python Enhancement Proposal) 668, "externally managed environment").
- 어느 쪽이든 좋다. 고른 이유를 decisions.md에 적는다.

---

## 설계 질문

1. 파일을 어떻게 나눌까? 최소한 "자료구조 3개", "명령어 로직", "입력 파싱", "출력 형식", "REPL"을 각각 어디에 둘지 정한다.
2. 명령어 로직(SET이 무엇을 하는가)과 출력 형식(`(integer) 1`을 어떻게 찍는가)을 같은 함수에 둘까, 나눌까? 나누면 테스트할 때 무엇이 쉬워지나?
3. 시간을 쓰는 코드(TTL, Time To Live)는 테스트에서 어떻게 다룰까? 3초짜리 테스트를 매번 기다릴 수는 없다. (Step 7에서 다시 나온다. 지금은 질문만 기억해 둔다.)

---

## 힌트

<details>
<summary>힌트 1: 폴더 구조의 방향</summary>

"이 파일을 고칠 이유는 무엇인가?"를 파일마다 하나씩만 갖게 나눈다. 해시맵 파일은 해시맵 동작이 바뀔 때만, 출력 파일은 출력 형식이 바뀔 때만 고친다. 이것을 단일 책임 원칙(Single Responsibility Principle)이라 부른다.
</details>

<details>
<summary>힌트 2: 구조 예시 (반드시 따를 필요 없음)</summary>

```text
mini_redis/
  __init__.py
  __main__.py            # python -m mini_redis 로 실행되는 진입점. cli의 시작 함수만 부른다
  cli.py                 # REPL 루프: 입력 → parser → commands → formatter → 출력
  doubly_linked_list.py  # 자료구조 1
  hash_map.py            # 자료구조 2
  min_heap.py            # 자료구조 3
  store.py               # 저장소: 키·값·LRU·TTL·메모리 계산 (문자열 출력 모름)
  parser.py              # 입력 한 줄 → 토큰 목록
  commands.py            # 토큰 → 인자 검증 → store 호출 → 결과
  formatter.py           # 결과 → "(integer) 1" 같은 출력 문자열
tests/
  test_doubly_linked_list.py
  test_hash_map.py
  ...
docs/
```
</details>

<details>
<summary>힌트 3: 로직과 출력을 나누는 이유</summary>

`store.set("a", "1")`이 파이썬 값(예: 성공 여부, 정수, `None`)을 돌려주면, 테스트는 문자열 비교 없이 값으로 검증할 수 있다. 출력 형식이 바뀌어도(예: KEYS를 `1)` 스타일로 바꾸기) store 테스트는 건드리지 않는다. 대신 "OK"와 값 문자열 `"OK"`처럼 **파이썬 타입이 같은데 출력이 달라야 하는 경우**를 어떻게 구분할지는 Step 3에서 정해야 한다.
</details>

---

## 흔한 실수

- 패키지 안 파일을 `python mini_redis/cli.py`로 직접 실행하다가 `ModuleNotFoundError`를 만난다. → 프로젝트 루트에서 `python -m mini_redis`로 실행한다.
- 최신 파이썬에서만 되는 문법을 쓰고 3.8 확인을 마지막까지 미룬다.
- 테스트를 "나중에 한 번에" 쓰려다가 버그가 어느 단계에서 생겼는지 모른다.
- git 커밋 없이 여러 단계를 진행하다가 되돌릴 지점을 잃는다.

---

## 스스로 테스트할 것

- 항상 통과하는 테스트 1개만 든 테스트 파일을 만들고, 테스트 명령이 그것을 찾아 실행하는지 본다. 테스트 0개가 실행됐는데 `OK`(Python 3.11 이하) 또는 `NO TESTS RAN`(3.12 이상)이 뜨면 탐색 경로나 파일 이름(`test_*.py`)이 틀린 것이다. **실행된 테스트 개수**를 반드시 확인한다.

---

## 이해도 셀프 체크

- [ ] `python -m`이 import 경로를 어떻게 바꾸는지 설명할 수 있다
- [ ] 3.8에서 안 되는 문법 3개를 댈 수 있다
- [ ] 로직과 출력을 분리하는 이유를 테스트 관점에서 설명할 수 있다

다음 단계: [Step 1. 이중 연결 리스트](step1-doubly-linked-list.md)
