# 용어집

> 정의는 정확한 용어로 적었다. 이름이 다른 분야에서 온 용어는 기원을 함께 적었다. 기원을 알면 용어가 떠오르기 쉽다.
> 처음 나오는 단계를 함께 적었다.
> 약어는 문서마다 처음 나올 때 `TTL(Time To Live)`처럼 원래 이름을 붙였다. 아래 "약어 풀이"에 전체 목록이 있다.

## 약어 풀이

### 미션 핵심

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| Redis | REmote DIctionary Server | 원격 사전 서버. "Dictionary"는 키→값 사상(해시맵) |
| TTL | Time To Live | 데이터가 유효한 남은 시간 |
| LRU | Least Recently Used | 가장 오래전에 사용한 것 |
| OOM | Out Of Memory | 메모리 부족 |
| CLI | Command-Line Interface | 명령줄 인터페이스 (글자로 명령을 입력하는 화면) |
| REPL | Read-Eval-Print Loop | 읽기 → 평가 → 출력을 반복하는 대화형 실행기 |
| RESP | REdis Serialization Protocol | Redis 클라이언트·서버가 주고받는 직렬화 형식 |
| UTF-8 | Unicode Transformation Format - 8-bit | 유니코드 문자를 8비트(1바이트) 단위로 1~4바이트에 담는 인코딩 |
| maxmemory | maximum memory | 최대 메모리 한도 |
| Pub/Sub | Publish/Subscribe | 발행/구독 |
| O (Big-O의 O) | *Ordnung* (독일어) | 차수(증가하는 정도) |

### Redis 명령 이름

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| DEL | delete | 키 삭제 |
| DBSIZE | database size | 데이터베이스에 있는 키 개수 |
| CONFIG | configuration | 설정 |
| INFO | information | 상태 정보 |
| ERR | error | 에러 응답의 머리말 (`(error) ERR ...`) |

### 자료구조·알고리즘

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| ADT | Abstract Data Type | 추상 자료형 |
| BST | Binary Search Tree | 이진 탐색 트리 |
| AVL | Adelson-Velsky and Landis | 1962년에 이 트리를 발표한 두 사람의 성. 높이 균형을 스스로 유지하는 이진 탐색 트리 |
| DFS | Depth-First Search | 깊이 우선 탐색 |
| BFS | Breadth-First Search | 너비 우선 탐색 |
| FIFO | First In, First Out | 먼저 넣은 것이 먼저 나온다 (큐) |
| LIFO | Last In, First Out | 나중에 넣은 것이 먼저 나온다 (스택) |
| LFU | Least Frequently Used | 가장 적게 사용한 것 |
| RPN | Reverse Polish Notation | 역폴란드 표기법 (후위 표기법) |
| FNV | Fowler-Noll-Vo | 해시 함수를 만든 세 사람의 성 |
| djb2 | Daniel J. Bernstein의 해시 | 만든 사람 이름 머리글자(djb)를 딴 문자열 해시 함수 |
| XOR | eXclusive OR | 배타적 논리합 (두 비트가 다르면 1) |
| deque | double-ended queue | 양쪽 끝에서 넣고 뺄 수 있는 큐 |

### 파이썬 이름

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| `dict` | dictionary | 사전 (키→값 저장) |
| `int` | integer | 정수 |
| `str` | string | 문자열 |
| `len` | length | 길이 |
| `bool` | boolean | 참/거짓. 수학자 조지 불(George Boole)의 이름에서 왔다 |
| `float` | floating-point number | 부동소수점 수 |
| `inf` | infinity | 무한대 |
| `min` / `max` | minimum / maximum | 최솟값 / 최댓값 |
| `prev` | previous | 이전 |
| `arr` | array | 배열 |
| `tmp` | temporary | 임시 |
| `cmd` | command | 명령 |
| `lo` / `hi` | low / high | 아래 경계 / 위 경계 |
| `def` | define | 함수 정의 |
| `elif` | else if | 그렇지 않고 만약 |
| `eval` | evaluate | 평가 (식을 계산) |
| `ord` | ordinal | 서수. 문자의 순서 번호(유니코드 코드 포인트) |
| `sys` | system | 시스템 (인터프리터 관련 정보 모듈) |
| `std` | standard | C++ 표준 라이브러리 이름공간 (`std::vector`) |
| `heapq` | heap queue | 힙으로 만든 우선순위 큐 모듈 |
| `functools` | function tools | 함수를 다루는 도구 모듈 |
| `lru_cache` | Least Recently Used cache | LRU 방식으로 결과를 캐시하는 데코레이터 |
| `shlex` | shell lexer | 셸 문법을 토큰으로 나누는 어휘 분석기 |
| `ctypes` | C types | C 언어 자료형을 파이썬에서 다루는 모듈 |
| `__init__` | initialize | 객체 초기화 메서드 |
| `__repr__` | representation | 객체를 개발자용 문자열로 나타내기 |
| `__len__` | length | `len()`이 부르는 메서드 |
| `__iter__` | iterator | 반복자를 돌려주는 메서드 |
| `TypeVar` | Type Variable | 타입 변수 (제네릭의 자리 표시자) |
| `EOFError` | End Of File Error | 입력이 끝났을 때 나는 예외 |
| `perf_counter` | performance counter | 성능 측정용 고해상도 시계 |
| docstring | documentation string | 함수·클래스 첫 줄에 쓰는 설명 문자열 |
| f-string | formatted string literal | `f"..."` 형식의 문자열 |
| `utf8` | Unicode Transformation Format - 8-bit | 미션 공식 `len(utf8(key))`에서 "UTF-8 바이트로 바꾸기" |
| CPython | C 언어로 구현한 표준 Python | python.org에서 받는 기본 파이썬 |

### 도구·개발 환경

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| `venv` | virtual environment | 가상환경 |
| `pip` | Pip Installs Packages | 파이썬 패키지 설치 도구. 이름 안에 자기 이름이 다시 들어가는 재귀 약어 |
| `pyenv` | Python environment | 파이썬 버전 관리 도구 |
| PEP | Python Enhancement Proposal | 파이썬 개선 제안서 |
| PR | Pull Request | 내 브랜치 변경을 합쳐 달라는 요청 |
| VS Code | Visual Studio Code | 마이크로소프트의 코드 편집기 |
| AI | Artificial Intelligence | 인공지능 |

### 컴퓨터 일반

| 약어 | 원래 이름 | 뜻 |
|---|---|---|
| CPU | Central Processing Unit | 중앙 처리 장치 |
| RAM | Random Access Memory | 주기억장치. 어느 위치든 같은 시간에 접근 가능 |
| EOF | End Of File | 입력(파일)의 끝 |
| ASCII | American Standard Code for Information Interchange | 미국 정보 교환 표준 부호 (영문·숫자 128자) |
| UTC | Coordinated Universal Time | 협정 세계시. 영어 순서(CUT)와 프랑스어 순서(TUC) 사이에서 정한 표기 |
| NTP | Network Time Protocol | 네트워크로 시계를 맞추는 규약 |
| IP | Internet Protocol | 인터넷 프로토콜 |
| DNS | Domain Name System | 도메인 이름을 IP 주소로 바꾸는 체계 |
| RFC | Request for Comments | 인터넷 표준 문서 |
| IBM | International Business Machines | 미국 컴퓨터 회사 |
| HP | Hewlett-Packard | 창업자 두 사람(휴렛, 패커드)의 성을 딴 회사 |
| PARC | Palo Alto Research Center | 제록스(Xerox)의 연구소 |
| SRP | Single Responsibility Principle | 단일 책임 원칙 |
| SOLID | Single responsibility, Open-closed, Liskov substitution, Interface segregation, Dependency inversion | 객체지향 설계 원칙 다섯 개의 머리글자 |
| vs | versus | 라틴어 "~에 맞서". 비교 대상 둘을 나란히 놓을 때 |

## 저장소·Redis

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| Redis | 메모리에 데이터를 두는 Key-Value 저장소 | **RE**mote **DI**ctionary **S**erver의 줄임말. 2009년 살바토레 산필리포(Salvatore Sanfilippo)가 만들었다. "Dictionary"는 키→값 사상(해시맵)을 뜻한다 | - |
| 인메모리 (in-memory) | 데이터를 디스크가 아니라 주기억장치(RAM)에 두는 방식. 빠르지만 프로그램이 끝나면 사라진다 | | - |
| Key-Value 저장소 | 키 하나에 값 하나를 대응시켜 저장·조회하는 저장소 | | 3 |
| RESP | Redis 클라이언트와 서버가 명령과 응답을 주고받는 직렬화 형식 (단순 문자열, 에러, 정수, 벌크 문자열, 배열 등) | **RE**dis **S**erialization **P**rotocol | 3 |
| OOM | 메모리가 부족한 상태 | **O**ut **O**f **M**emory | 5 |

## 복잡도·분석

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| Big-O 표기 | 입력 크기 n이 커질 때 실행 단계 수가 늘어나는 정도의 상한을 나타내는 표기 | 독일 수학자 바흐만(1894)이 쓰고 란다우가 퍼뜨렸다. O는 독일어 *Ordnung*(차수)의 머리글자 | 1 |
| 분할 상환 분석 (amortized analysis) | 가끔 비싼 연산이 있어도, 연산 여러 번의 총비용을 횟수로 나눈 평균으로 비용을 말하는 분석 | 회계 용어 amortization(큰 비용을 여러 기간에 나눠 갚음). 타잔(Tarjan)이 1985년 정리 | 2 |
| 불변식 (invariant) | 어떤 연산을 해도 항상 참이어야 하는 조건 | 수학의 불변량(변환해도 변하지 않는 성질) | 1, 5 |

## 연결 리스트

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 참조 (reference) | 객체가 메모리 어디에 있는지 가리키는 값. 파이썬 변수는 객체의 참조를 담는다 | | 1 |
| 노드 (node) | 연결 구조의 원소 하나. 데이터와 다른 노드의 참조를 가진다 | 라틴어 *nodus*(매듭). 그래프 이론에서 선이 만나는 점 | 1 |
| 단일 / 이중 연결 리스트 | 노드가 다음 노드만 / 이전·다음 노드를 모두 참조하는 리스트 | | 1 |
| 더미 노드, 센티넬 노드 (sentinel node) | 데이터를 담지 않고 리스트 양 끝에 항상 있는 특수 노드. 경계 조건 분기를 없앤다 | sentinel은 "보초병". 리스트의 경계를 지키는 노드라는 뜻 | 1 |
| 동적 배열 (dynamic array) | 가득 차면 더 큰 배열로 옮겨 크기가 늘어나는 배열. 파이썬 `list` | | 1, 보너스 1 |

## 해시맵

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 해시 함수 (hash function) | 임의 길이 입력을 정해진 범위의 정수로 바꾸는 함수. 결정적이고 고르게 퍼져야 한다 | hash = "잘게 다져 섞다"(프랑스어 *hacher*) | 2 |
| 버킷 (bucket) | 해시 테이블 배열의 칸 하나. 체이닝에서는 체인 하나를 가진다 | 영어 "양동이" | 2 |
| 충돌 (collision) | 서로 다른 키가 같은 버킷 번호를 받는 것 | | 2 |
| 비둘기집 원리 (pigeonhole principle) | n개의 칸에 n+1개 이상을 넣으면 적어도 한 칸에는 2개 이상이 들어간다 | 디리클레(1834)의 *Schubfachprinzip*(서랍 원리) | 2 |
| 체이닝 (separate chaining) | 버킷마다 리스트를 두고, 같은 버킷에 온 엔트리를 그 리스트에 모두 넣는 충돌 해결 방식 | chain = 사슬. 엔트리가 줄줄이 연결된 모양 | 2 |
| 개방 주소법 (open addressing) | 충돌 시 배열의 다른 빈칸을 규칙에 따라 찾아 넣는 방식. CPython `dict`가 사용 | 엔트리의 위치(주소)가 해시값 하나로 고정되지 않고 열려 있다는 뜻 | 2 |
| 로드 팩터 (load factor) | 엔트리 수 / 버킷 수. 평균 체인 길이 | | 2 |
| 재해싱 (rehashing) | 버킷 수가 바뀐 뒤 모든 엔트리의 버킷 번호를 다시 계산해 옮기는 것 | | 2 |
| 다항식 해시 (polynomial rolling hash) | 이전 해시값에 상수를 곱하고 다음 문자 값을 더하는 것을 반복하는 문자열 해시 | | 2 |
| 해시 플러딩 (hash flooding) | 같은 버킷에 몰리는 키를 대량으로 보내 해시 테이블을 O(n)으로 만드는 서비스 거부 공격 | flood = 범람 | 2 |

## 힙·트리

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 이진 트리 (binary tree) | 모든 노드의 자식이 최대 2개인 트리 | | 6 |
| 완전 이진 트리 (complete binary tree) | 마지막 층을 뺀 모든 층이 차 있고 마지막 층은 왼쪽부터 채워진 이진 트리 | | 6 |
| 힙 (heap) | 모든 노드에서 부모 ≤ 자식(최소 힙)인 완전 이진 트리. 배열로 저장 | "쌓아 올린 더미". 윌리엄스(1964)가 힙 정렬과 함께 소개. 메모리의 "힙 영역"과는 이름만 같다 | 6 |
| 힙 속성 (heap property) | 부모와 자식 사이의 크기 관계 조건 | | 6 |
| sift up / sift down | 힙 속성이 깨진 원소를 위로 / 아래로 옮기며 고치는 연산. 미션의 `_heapify_up` / `_heapify_down` | sift = 체로 거르다 | 6 |
| 사전식 비교 (lexicographic order) | 첫 원소부터 비교하고 같으면 다음 원소를 비교하는 순서. 파이썬 튜플 비교 방식 | 사전(lexicon)에서 단어를 정렬하는 방식 | 6 |
| 전위·중위·후위 순회 | 노드 자신을 자식보다 먼저·가운데·나중에 방문하는 순회 | pre(먼저), in(가운데), post(나중) | 보너스 3 |

## 캐시·LRU·TTL

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 캐시 (cache) | 자주 쓰는 데이터를 더 빠른 저장소에 복사해 두는 것 | 프랑스어 *cacher*(숨기다). 1960년대 IBM이 CPU 고속 버퍼 메모리에 붙인 이름 | 5 |
| 제거 (eviction) | 메모리가 찼을 때 정책에 따라 키를 내보내는 것 | 법률 용어 "퇴거" | 5 |
| LRU | 가장 오래전에 사용된 항목부터 내보내는 정책 | **L**east **R**ecently **U**sed. 운영체제 가상 메모리의 페이지 교체 알고리즘 이름 | 5 |
| LFU / FIFO | 사용 횟수가 가장 적은 것 / 가장 먼저 들어온 것부터 내보내는 정책 | Least Frequently Used / First In First Out | 5 |
| 근사 LRU (approximated LRU) | 키 몇 개를 무작위로 골라 그중 가장 오래된 것을 내보내는 방식. 실제 Redis가 `maxmemory-policy`를 `*-lru`로 설정했을 때 사용 (기본 정책 `noeviction`은 제거하지 않고 OOM 에러) | | 5 |
| TTL | 데이터가 유효한 남은 시간 | **T**ime **T**o **L**ive. 인터넷 IP 패킷 헤더 필드(RFC 791, 1981)와 DNS 레코드에서 쓰던 이름 | 7 |
| 만료 시각 (expire_at) | 키가 만료되는 절대 시각 | | 7 |
| 지연 삭제 (lazy deletion) | 무효가 된 항목을 바로 지우지 않고, 나중에 꺼낼 때 무효인지 확인해 버리는 전략 | lazy = 필요한 순간까지 미룸 (지연 평가와 같은 계열) | 7 |
| 무효 항목 (stale entry) | 원본 정보가 바뀌어 더 이상 맞지 않는 복사본·기록 | stale = (음식이) 상한, 오래된 | 7 |
| 진실의 출처 (source of truth) | 같은 정보가 여러 곳에 있을 때 기준으로 삼는 한 곳 | | 7 |
| 수동 만료 / 능동 만료 | 접근할 때 확인해 지우는 방식 / 주기적으로 찾아 지우는 방식 | passive / active expiration | 7 |

## 시간

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 유닉스 시간 (Unix time) | 1970-01-01 00:00:00 UTC부터 흐른 초 | epoch = "시대의 기점" | 7 |
| 벽시계 시간 (wall clock) | 실제 달력·시계 시각. 조정되면 뒤로 갈 수 있다. `time.time()` | 벽에 걸린 시계 | 7 |
| 단조 시계 (monotonic clock) | 절대 뒤로 가지 않는 시계. 경과 시간 측정용. `time.monotonic()` | 수학의 단조 함수 | 7 |

## CLI·파싱

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| CLI | 텍스트 명령으로 조작하는 인터페이스 | **C**ommand **L**ine **I**nterface | 4 |
| REPL | 읽기·실행·출력을 반복하는 대화형 실행 환경 | **R**ead-**E**val-**P**rint **L**oop. Lisp의 `(loop (print (eval (read))))`에서 옴 | 4 |
| 토큰 / 토큰화 (tokenize) | 의미를 가진 최소 단위 / 문자열을 토큰 목록으로 자르는 것 | token = 표시, 증표 | 4 |
| 파싱 (parsing) | 토큰에서 구조와 의미를 해석하는 것 | 라틴어 *pars orationis*(품사). 문장을 품사로 나누는 문법 분석 | 4 |
| 유한 상태 기계 (finite state machine) | 유한한 상태와, 입력에 따른 상태 전이로 동작을 정하는 모델 | 계산 이론의 오토마타 이론 | 4 |
| 이스케이프 (escape) | 특수 문자(따옴표 등)를 일반 문자로 쓰기 위해 앞에 `\` 등을 붙이는 것 | 특수 의미에서 "벗어나게" 한다는 뜻 | 4 |
| EOF | 입력의 끝. 파이썬 `input()`은 `EOFError`를 낸다 | **E**nd **O**f **F**ile | 4 |

## 설계·테스트

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 단일 책임 원칙 (SRP) | 모듈(클래스·함수)은 바뀌어야 할 이유가 하나여야 한다 | 로버트 C. 마틴이 정리한 SOLID 원칙의 S | 0 |
| 캡슐화 (encapsulation) | 내부 구현을 숨기고 정해진 메서드로만 접근하게 하는 것 | capsule = 작은 상자 | 3 |
| 의존성 주입 (dependency injection) | 필요한 객체·함수를 내부에서 만들지 않고 밖에서 넣어 주는 설계 | 마틴 파울러가 2004년 글에서 이름을 정착시킴 | 2, 7 |
| 가짜 시계 (fake clock) | 테스트에서 시각을 마음대로 정할 수 있는 시계 대체물 | | 7 |
| 회귀 (regression) | 전에 되던 기능이 수정 후 다시 깨지는 것 | 통계학의 "회귀"가 아니라 "뒤로 돌아감"의 뜻 | 4 |
| 불안정한 테스트 (flaky test) | 코드는 그대로인데 실행마다 통과·실패가 바뀌는 테스트 | flaky = 잘 부서지는, 믿을 수 없는 | 7 |
| 속성 기반 테스트 (property-based testing) | 무작위 입력을 많이 만들어 "항상 성립해야 하는 성질"을 검사하는 테스트 | 하스켈의 QuickCheck(2000)에서 퍼짐 | 8 |
| 테스트 오라클 (test oracle) | 테스트에서 기대 결과(정답)를 알려 주는 기준 (예: `sorted()` 결과) | 고대 그리스의 신탁(oracle). 정답을 알려 주는 존재 | 6 |

## 보너스

| 용어 | 정의 | 이름의 기원 | 단계 |
|---|---|---|---|
| 히스테리시스 (hysteresis) | 늘리는 기준과 줄이는 기준 사이에 간격을 두어 경계에서 상태가 계속 뒤바뀌지 않게 하는 설계 | 그리스어 *hysterēsis*(뒤처짐). 물리학에서 자성체가 자기장 변화를 늦게 따라가는 현상 | 보너스 1 |
| 추상 자료형 (ADT) | 제공하는 연산과 그 동작 규칙만 정한 명세. 구현 방법은 정하지 않는다 | **A**bstract **D**ata **T**ype | 보너스 2 |
| 스택 (stack) | 나중에 넣은 것이 먼저 나오는(LIFO) ADT | "포개 쌓은 더미". 1955년 바우어·자멜존의 *Operationskeller* 제안, 1957년 *Kellerprinzip*(지하 저장고 원리) 특허 | 보너스 2 |
| 큐 (queue) | 먼저 넣은 것이 먼저 나오는(FIFO) ADT | 프랑스어 *queue*(꼬리, 줄) | 보너스 2 |
| 덱 (deque) | 양쪽 끝에서 넣고 뺄 수 있는 ADT | **d**ouble-**e**nded **que**ue | 보너스 2 |
| 원형 버퍼 (circular buffer) | 고정 길이 배열의 시작·끝 위치를 나머지 연산으로 돌려 쓰는 큐 구현 | 배열의 끝이 처음과 이어진 고리(ring)처럼 쓰인다는 뜻 | 보너스 2 |
| 재귀 (recursion) | 함수가 더 작은 같은 문제로 자기 자신을 호출하는 것. 기저 사례가 필요하다 | 라틴어 *recurrere*(되돌아 달리다) | 보너스 3 |
| 호출 스택 (call stack) | 함수 호출마다 실행 정보(프레임)를 쌓아 두는 스택 | | 보너스 3 |
| DFS / BFS | 한 갈래를 끝까지 먼저 / 가까운 층부터 차례로 방문하는 탐색. 각각 스택 / 큐와 짝 | **D**epth-**F**irst / **B**readth-**F**irst **S**earch | 보너스 3 |
| 폴란드 표기법 / 역폴란드 표기법 | 연산자를 피연산자 앞 / 뒤에 쓰는 수식 표기. 수식 트리의 전위 / 후위 순회 결과 | 폴란드 수학자 우카시에비치(1924) | 보너스 3 |
| 이진 탐색 트리 (BST) | 모든 노드에서 왼쪽 서브트리 전체 < 노드 < 오른쪽 서브트리 전체인 이진 트리 | **B**inary **S**earch **T**ree | 보너스 4 |
| 중위 후속자 (inorder successor) | 정렬 순서에서 어떤 노드 바로 다음 노드. 오른쪽 서브트리의 가장 왼쪽 노드 | | 보너스 4 |
| 히버드 삭제 (Hibbard deletion) | 자식 2개인 노드를 중위 후속자로 바꿔 지우는 BST 삭제 방법 | 토머스 히버드(1962) | 보너스 4 |
| AVL 트리 / 레드-블랙 트리 | 회전으로 높이를 O(log n)으로 유지하는 균형 BST | AVL = 아델손-벨스키·란디스의 머리글자(1962). 레드-블랙은 바이어(1972)의 대칭 이진 B-트리를 기바스·세지윅(1978)이 정리 | 보너스 4 |
| 스킵 리스트 (skip list) | 여러 층의 연결 리스트로 평균 O(log n) 탐색을 하는 자료구조. Redis Sorted Set이 사용 | 윌리엄 퓨(William Pugh, 1990). 위층 리스트가 원소를 건너뛴다(skip)는 뜻 | 보너스 4 |
| 발행·구독 (publish/subscribe) | 발행자가 채널로 보낸 메시지를 그 채널의 모든 구독자가 받는 메시징 패턴 | 신문·잡지의 출판(publish)과 정기 구독(subscribe) | 보너스 5 |
| 팬아웃 (fan-out) | 메시지 하나가 여러 수신자에게 복사되어 퍼지는 것 | 전자공학에서 출력 하나가 연결된 입력 개수를 뜻하던 말. 부채(fan)처럼 펼쳐진다는 뜻 | 보너스 5 |
| 보내고 잊기 (fire-and-forget) | 전달 확인이나 저장 없이 보내기만 하는 방식. 실제 Redis Pub/Sub | 군사 용어. 발사 후 유도가 필요 없는 미사일 | 보너스 5 |
| 느슨한 결합 (loose coupling) | 구성 요소들이 서로의 내부를 모르고 약속된 접점만으로 연결된 상태 | | 보너스 5 |
