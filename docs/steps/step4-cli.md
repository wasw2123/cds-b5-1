# Step 4. CLI(Command-Line Interface): REPL(Read-Eval-Print Loop) · 따옴표 파싱 · 에러 표준

> **미션 리마인더**
> - 요구사항 4-5 (CLI)
>   - 프롬프트 `mini-redis> ` 출력 → 입력 읽기 → 파싱 → 실행 → 결과 출력, 반복
>   - `exit` 또는 `quit`으로 종료
> - 에러 문구 (그대로 복사해서 쓴다)
>   ```text
>   (error) ERR unknown command '<cmd>'
>   (error) ERR wrong number of arguments for '<cmd>' command
>   (error) ERR value is not an integer or out of range
>   (error) OOM command not allowed when used_memory > 'maxmemory'
>   ```
> - 값 파싱: `"Alice"` 같은 큰따옴표 입력 허용. 최소 요구는 "공백 없는 값" 또는 "큰따옴표로 감싼 값" 중 하나. (권장: 둘 다)
> - 미션 예시의 used_memory:22는 **따옴표를 뺀 값**으로 계산한 결과다 (Step 5에서 확인).

---

## 이 단계의 완료 조건

- [ ] `python -m mini_redis`(또는 내가 정한 명령)로 REPL이 뜬다
- [ ] `SET greeting "hello world"`에서 값이 `hello world` 하나로 들어간다
- [ ] unknown command, wrong number of arguments 에러가 정확한 문구로 나온다. 정수 파싱 함수는 단위 테스트에서 정수 에러를 낸다 (명령 연결은 Step 5 CONFIG(configuration) SET, Step 7 EXPIRE. OOM(Out Of Memory)은 Step 5)
- [ ] 에러가 나도 REPL이 종료되지 않는다
- [ ] Ctrl+D(입력 끝), Ctrl+C(중단)에서 traceback 없이 처리된다
- [ ] 파서가 REPL과 분리된 함수라서 단독으로 테스트된다

---

## 사전 지식

### 자가 진단 질문
1. `"a  b".split()`과 `"a  b".split(" ")`의 결과는 각각?
2. `input()`은 사용자가 Ctrl+D를 누르면 어떻게 되나?
3. `int("1_000")`(`int` = integer), `int(" 12 ")`, `int("+5")`는 각각 에러인가?
4. 한 글자씩 읽으며 따옴표 안·밖을 구분하는 코드를 그려 볼 수 있는가?

### 1) REPL
- Read(읽기) → Eval(실행) → Print(출력) → Loop(반복). 사용자가 한 줄 입력하면 즉시 결과를 보여 주는 대화형 실행 환경이다.
- 용어 기원: Lisp 언어에서 대화형 실행기를 `(loop (print (eval (read))))`(`eval` = evaluate)라는 한 줄로 만들 수 있었는데, 이 네 함수 이름을 그대로 딴 것이다. 파이썬을 그냥 `python`으로 켰을 때 나오는 `>>>`도 REPL이다.

### 2) 입력 받기와 종료 신호
- `input("mini-redis> ")`는 프롬프트를 찍고 한 줄을 읽는다 (줄바꿈 문자는 빠진다).
- 입력이 끝나면(터미널에서 Ctrl+D, 파일·파이프 입력의 끝) `EOFError`(End Of File Error) 예외가 난다.
- Ctrl+C를 누르면 `KeyboardInterrupt` 예외가 난다.
- 둘 다 잡지 않으면 traceback이 화면에 찍히며 종료된다.

### 3) 토큰화와 파싱
- **토큰화(tokenize)**: 입력 문자열을 의미 있는 조각(토큰) 목록으로 자르는 것. `SET a "x y"` → `["SET", "a", "x y"]`.
- **파싱(parse)**: 토큰 목록에서 구조와 의미를 해석하는 것 (어떤 명령인지, 인자가 몇 개인지).
- `str.split()`(`str` = string)은 공백으로만 자르므로 `"x y"`를 두 토큰으로 나눠 버린다. 따옴표를 처리하려면 직접 토큰화해야 한다.
- 용어 기원: parse는 라틴어 *pars orationis*(품사, part of speech)에서 왔다. 원래 문법 시간에 문장을 품사 단위로 나눠 분석하는 일을 뜻했다. token은 "표시, 증표"라는 뜻으로, 컴파일러 분야에서 "의미를 가진 최소 단위"를 가리키게 되었다.

### 4) 유한 상태 기계 (finite state machine)
- 현재 **상태**와 **입력 하나**로 다음 상태와 할 일이 결정되는 모델이다.
- 따옴표 처리는 상태 2개로 충분하다: "따옴표 밖", "따옴표 안". 같은 공백 문자라도 상태에 따라 "토큰 끝"이 되기도 하고 "값의 일부"가 되기도 한다.
- 용어 기원: 계산 이론의 오토마타(automata) 이론에서 온 용어다. 상태의 개수가 유한하다는 뜻이다.

### 5) 파이썬 `int()`는 생각보다 관대하다
직접 실행해서 확인해 본다.
- `int(" 12 ")` → 12 (앞뒤 공백 허용)
- `int("+5")` → 5
- `int("1_000")` → 1000 (Python 3.6부터 숫자 사이 밑줄 허용)
- `int("٣")` → 3 (아라비아-인도 숫자 ٣도 10진 숫자로 인정)
- `"²".isdigit()`은 `True`인데 `int("²")`는 `ValueError`
- 실제 Redis(REmote DIctionary Server)는 이런 입력 대부분을 정수로 받지 않는다. 얼마나 엄격하게 할지 decisions.md에 정한다.
- 반대로 `isdigit()`으로 검사하면 `"-1"`이 거부되어 `EXPIRE a -1`(즉시 만료)이 정수 에러가 되고, `"²"`는 검사를 통과한 뒤 `int()`에서 `ValueError`로 터진다.
- "정수가 아님"(정수 에러)과 "정수지만 허용 범위 밖"(예: `CONFIG SET maxmemory -5`(`maxmemory` = maximum memory))을 구분해서 생각한다.
- "out of range": 파이썬 정수는 크기 제한이 없지만 Redis는 64비트 부호 있는 정수 범위를 쓴다. 범위 검사를 할지 정한다.

### 6) 예외로 에러 전달하기
- 깊은 곳(인자 검사, 정수 변환)에서 에러를 발견하면 **예외를 던지고**, REPL 루프에서 잡아 에러 문구를 출력하는 구조가 흔하다.
- 에러 종류마다 예외 클래스를 만들면(예: 인자 개수 에러, 정수 에러, OOM 에러) 출력 문구를 한 곳에서 관리할 수 있다.
- 예상한 에러는 사용자에게 정해진 문구로 보여 주고, 예상하지 못한 내부 에러를 traceback 그대로 보여 주지 않는다 (보안 관점에서도 내부 정보를 노출하지 않는 것이 원칙).

---

## 설계 질문

1. 닫히지 않은 따옴표 `SET a "abc`는? 에러? 줄 끝까지를 값으로?
2. 빈 문자열 `SET a ""`는 허용할까?
3. 단어 중간의 따옴표 `ab"cd"`는?
4. 값 안에 큰따옴표를 넣는 방법(이스케이프 `\"`)을 지원할까? (선택)
5. 빈 줄이나 공백만 있는 줄에는 무엇을 출력할까?
6. 에러 문구의 `'<cmd>'`(`cmd` = command)에는 사용자가 입력한 그대로(`'get'`)를 넣을까, 대문자(`'GET'`)로 넣을까? 미션 예시는 `GET`을 입력해 `'GET'`이 나온 것이라 어느 쪽인지 알 수 없다.
7. `exit`, `quit`는 대소문자를 구분할까?
8. 명령어별 인자 개수 규칙을 어디에 모아 둘까?

---

## 힌트

<details>
<summary>힌트 1: 토큰화의 방향</summary>

입력을 한 글자씩 읽는다. 지금까지 모은 글자(현재 토큰)와 "지금 따옴표 안인가?"라는 상태 하나만 관리한다. 각 글자가 공백일 때, 큰따옴표일 때, 그 외일 때 상태별로 무엇을 할지 표로 적어 본다 (2개 상태 × 3종 글자 = 6칸).
</details>

<details>
<summary>힌트 2: 빈 문자열 토큰과 루프 구조</summary>

- `""`를 빈 값으로 받으려면 "현재 토큰이 비어 있다"와 "토큰이 아직 시작되지 않았다"를 구분해야 한다. 플래그가 하나 더 필요한지 생각해 본다.
- REPL 루프의 한 바퀴: 프롬프트 출력·입력 → (빈 줄이면 다음 바퀴) → 종료 명령 확인 → 토큰화 → 실행 → 출력. 예외 처리는 **루프 안쪽**에 두어야 에러가 나도 다음 바퀴로 간다. `EOFError`·`KeyboardInterrupt`는 어디서 잡아야 할지 따로 생각한다.
- 참고: 표준 라이브러리 `shlex.split()`(`shlex` = shell lexer)도 따옴표를 처리한다. 써도 미션 위반은 아니지만 작은따옴표·역슬래시 규칙이 섞여 있어 동작을 정확히 알고 써야 하고, 직접 만들어 보는 것이 학습 효과가 크다. 고른 쪽을 decisions.md에 적는다.
</details>

<details>
<summary>힌트 3: 명령 테이블</summary>

명령마다 "이름, 받는 인자 개수, 처리 함수"를 한 줄로 정의하고, 인자 개수 검사를 공통 코드 한 곳에서 하면 명령을 추가할 때 실수가 줄어든다. 이 테이블을 `dict`(dictionary) 없이 만들려면? (Step 3의 사전 지식 4번)
</details>

---

## 흔한 실수

- 예외 하나에 REPL 전체가 종료된다 (try가 루프 바깥에 있음).
- Ctrl+D에서 traceback이 찍힌다.
- 에러 문구 오타: `wrong number of argument` (s 빠짐), 작은따옴표 위치, `ERR`(error) 누락. → 치트시트에서 복사한다.
- `split()`으로 잘라서 `"hello world"`가 두 토큰이 된다.
- 따옴표까지 값에 저장해서 `GET`이 `""Alice""`처럼 찍히고 used_memory도 틀린다.
- `int()`의 관대함 때문에 `EXPIRE a 1_0`이 10초로 설정된다 (decisions.md에 정한 정책과 다르다면 버그).

---

## 스스로 테스트할 것

**토큰화 함수 단위 테스트** (입력 문자열 → 토큰 목록)
- `SET a b` → `["SET", "a", "b"]`
- `SET  a   b` (공백 여러 개) → 위와 같음
- `SET a "hello world"` → 토큰 3개, 마지막이 `hello world`
- `SET a ""` → decisions.md대로 (빈 문자열 토큰 1개 포함이면 토큰 3개)
- `SET a "abc` → decisions.md대로
- `   ` (공백만) → 토큰 0개

**정수 파싱 함수 단위 테스트**
- `"30"` → 30, `"0"` → 0
- `"abc"`, `""`, `"3.5"` → 정수 에러
- `"1_000"`, `" 12 "`, `"+5"`, `"٣"` → decisions.md의 엄격도대로

**REPL 통합 테스트**: 표준 입력을 파일·파이프로 넘겨 출력 전체를 비교한다.
```bash
printf 'SET a "x y"\nGET a\nHELLO\nGET\nexit\n' | python -m mini_redis
```
- 기대 출력을 파일로 저장해 두고 매번 비교하면 회귀(regression, 고친 기능이 다시 깨지는 것)를 잡는다.
- 파이프 입력에서는 프롬프트 뒤에 줄바꿈이 없어 출력이 한 줄에 붙어 보일 수 있다. 비교할 때 이 점을 고려한다.
- 입력 끝(EOF, End Of File)에서 traceback 없이 끝나는지도 같은 방법으로 확인한다 (`exit` 줄을 빼고 실행).

---

## 이해도 셀프 체크

- [ ] 내 토큰화 함수의 상태와 전이를 표로 그릴 수 있다
- [ ] 에러를 예외로 전달하고 루프에서 잡는 구조를 설명할 수 있다
- [ ] `EOFError`와 `KeyboardInterrupt`가 언제 발생하는지 말할 수 있다

다음 단계: [Step 5. 메모리 관리 + LRU(Least Recently Used)](step5-memory-and-lru.md)
