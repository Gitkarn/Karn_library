# 06. 스레드·프로세스·실행기

예상 소요 65분 · 선행 지식 중급 15강, 심화 04·05강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    작업의 대기와 계산을 구분하고 장치 접근, 데이터 전달, 작업자 시작과 정리 비용까지 고려해 실행기를 고릅니다.

## 이번 강의의 목표

- 순차 실행, 스레드 풀, 프로세스 풀의 적용 조건을 비교한다.
- `spawn`에서도 불러올 수 있는 워커를 작성하고 Future의 결과와 예외를 받는다.
- 중급 문서 검사에서 실패한 입력 뒤에도 작업을 이어가고 직렬화 크기를 비교한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

작은 파일 백 개를 읽고 본문을 반복 분석합니다. 두 단계의 작업을 같은 방식으로 풀에 보내면 어떤 비용이 생길까요? 한 파일에서 읽기 오류가 나면 다른 파일의 검사는 어느 위치에서 계속할 수 있을까요?

## 이론 1. 실행 위치와 병목

| 조건 | 먼저 고려할 실행 방식 | 함께 확인할 비용 |
|---|---|---|
| 짧은 작업 또는 입력이 적음 | 순차 호출 | 작업 준비와 결과 전달 비용까지 포함한 기준 |
| 동기 파일 읽기처럼 대기하는 작업 | 스레드 풀 | 열린 파일 수, 장치 경쟁, 메모리 공유에 필요한 동기화 |
| 순수 Python으로 하는 긴 계산 | 프로세스 풀 | 시작 비용, 프로세스 간 전달, 결과의 크기 |

스레드는 한 프로세스의 주소 공간을 공유합니다. 기본 GIL 사용 CPython에서는 일반적으로 여러 스레드가 순수 Python 바이트코드를 동시에 실행하지 못하지만, 블로킹 I/O에서 인터프리터를 놓는 동안 다른 스레드가 진행할 수 있습니다. GIL을 해제하는 확장 모듈이나 free-threaded 빌드에서는 적용 조건이 달라집니다. 프로세스는 각각의 인터프리터를 사용하므로 CPU 코어를 활용할 수 있습니다. 읽기와 계산 중 어느 쪽이 병목인지, 장치나 메모리 대역폭을 이미 포화시키는지 확인한 후 작업자 수를 정합니다.

!!! warning "흔한 오해"
    풀 크기를 늘릴수록 작업이 빨라진다는 보장은 없습니다. 작은 문서라면 풀을 만들고 값을 건네는 비용 때문에 순차 호출이 유리할 수 있습니다.

## 이론 2. Future와 실행기의 수명

`submit(function, *args)`는 동기 함수를 예약하고 `concurrent.futures.Future`를 반환합니다. 호출자가 `result()`를 부르면 완료를 기다린 뒤 결과를 받거나 작업이 낸 예외를 다시 받습니다. 문서 단위로 복구 가능한 읽기 오류는 그 Future를 받는 자리에서 기록할 수 있습니다. `with`로 관리하는 풀은 종료할 때 기본적으로 이미 제출한 작업이 마칠 때까지 기다립니다. 워커가 낸 일반 예외는 그 호출의 실패이므로 같은 실행기에 정상 작업을 다시 제출할 수 있습니다. 워커 프로세스가 비정상 종료해 `BrokenProcessPool`이 된 경우에는 풀이 더 이상 정상적으로 작동하지 않습니다.

!!! warning "흔한 오해"
    동기 `result()`를 이벤트 루프 스레드에서 기다리면 루프도 멈춥니다. 비동기 경계에서는 `await asyncio.to_thread(...)`나 `await loop.run_in_executor(...)`를 사용합니다. 호출을 기다리는 Task가 취소되어도 이미 실행 중인 스레드 함수가 즉시 중단되지는 않습니다.

## 이론 3. spawn과 데이터 전달

`get_context("spawn")`을 전달해 새 인터프리터에서도 코드를 실행해 봅니다. 워커 함수를 모듈 최상위에 두고, 풀 생성과 실행은 `if __name__ == "__main__":` 아래 진입점에서 시작합니다. 자식이 모듈을 읽을 때 풀이 다시 만들어지지 않아야 합니다. 전달할 함수와 인자, 반환값은 pickle을 사용할 수 있는 형태여야 합니다. 실습에서는 워커 자체가 [중급 CLI](../python-intermediate/document-check-cli.md)의 `check_lines`를 불러오고 줄 번호와 메시지 목록을 돌려줍니다.

`pickle.dumps`로 같은 프로토콜의 인자 크기를 비교하면 전달 크기를 비교할 수 있습니다. 이 크기는 직렬화된 인자만 나타냅니다. 실제 풀의 제어 메시지와 기동, 복사 및 역직렬화 시간은 별도로 측정해야 합니다. 여러 작은 작업을 한 번에 묶으면 전달 횟수를 줄일 수 있지만, 묶음이 너무 크면 작업자 간 부하가 불균형해지거나 개별 결과를 늦게 받을 수 있습니다.

!!! warning "흔한 오해"
    부모가 연 파일 객체를 프로세스 워커에 직접 보내는 방식은 이 호출 계약에 맞지 않습니다. 파일 경로를 보내 작업자에서 읽을지, 준비한 텍스트를 보낼지 수명과 데이터 크기를 기준으로 판단하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/threads-processes-and-executors/demo.py
```

```python
--8<-- "examples/python-advanced/threads-processes-and-executors/demo.py"
```

```text
--8<-- "examples/python-advanced/threads-processes-and-executors/demo.expected"
```

ID의 실제 값은 출력하지 않습니다. 스레드에서는 부모와 같은 PID와 다른 스레드 ID, 프로세스에서는 다른 PID와 올바른 제곱합을 확인합니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/threads-processes-and-executors/practice_starter.py
```

```python
--8<-- "examples/python-advanced/threads-processes-and-executors/practice_starter.py"
```

### 실습 1. spawn에서 검사 함수 실행하기

최상위 `inspect_text`에서 중급의 규칙을 적용하세요. 문서 이름은 부모에 두고 워커에서 줄 번호와 메시지만 돌려받으세요.

??? success "해설"
    워커 내부에서 `check_lines`를 불러오고 제너레이터를 소비해 기본 값의 목록을 만듭니다. 답안은 워커 프로세스마다 규칙을 한 번만 로드하도록 함수 내부 조회를 캐시합니다.

### 실습 2. 읽기 오류 다음 정상 문서 처리하기

없는 파일과 UTF-8 디코딩에 실패하는 파일 뒤에 정상 파일을 두세요. 읽기 오류 2건과 위반 2건을 확인하세요.

??? success "해설"
    읽기 Future와 검사 Future를 분리합니다. 읽기에서 받은 `OSError`와 `UnicodeDecodeError`만 문서 결과로 기록합니다. 검사에서 예상하지 못한 오류는 `result()`에서 호출자에게 전달합니다.

### 실습 3. 전달하는 데이터의 크기 비교하기

같은 한도를 가진 한 줄과 그 줄을 100번 반복한 텍스트의 직렬화 바이트 수를 비교하세요.

??? success "해설"
    `pickle.dumps`에 두 입력 모두 같은 프로토콜을 지정합니다. 크기의 대소 관계만 검사하고 소요 시간은 판단에 넣지 않습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/threads-processes-and-executors/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/threads-processes-and-executors/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/threads-processes-and-executors/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 스레드로 파일을 읽으면 PID와 스레드 ID는 어떻게 되나요?"
    ??? success "정답과 해설"
        예제에서 PID는 호출자와 같고 실행 스레드 ID는 호출자와 다릅니다.

??? question "Q2. spawn 프로세스에서 계산하면 PID는 어떻게 되나요?"
    ??? success "정답과 해설"
        별도 프로세스가 호출을 수행하므로 부모 PID와 다릅니다.

??? question "Q3. 워커 함수가 ValueError를 내면 어디에서 관찰하나요?"
    ??? success "정답과 해설"
        부모가 Future의 `result()`를 호출할 때 오류를 받습니다.

??? question "Q4. 일반 작업 예외를 처리한 뒤 같은 풀로 다시 계산할 수 있나요?"
    ??? success "정답과 해설"
        워커가 정상적으로 살아 있는 예제에서는 같은 풀로 거듭제곱을 제출하고 결과를 받을 수 있습니다.

??? question "Q5. 직렬화된 인자가 더 크면 어떤 사실을 확인할 수 있나요?"
    ??? success "정답과 해설"
        같은 프로토콜에서 인자 묶음의 바이트가 더 많았음을 확인합니다. 풀의 왕복 시간은 별도 실험으로 확인합니다.

```bash
python3 examples/python-advanced/threads-processes-and-executors/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 대기가 큰 I/O, 계산량이 큰 CPU 작업, 짧은 순차 작업을 구분한다.
    2. Future의 `result()`에서 값 또는 예외를 받는다.
    3. spawn을 위해 최상위 함수와 보호된 진입점을 사용한다.
    4. 본문과 결과를 넘기는 비용도 포함해서 풀의 이득을 확인한다.
    5. 결과를 모을 순서와 워커의 수행 순서를 독립적으로 정한다.

!!! failure "가장 흔한 실수 3가지"
    - 루프 스레드에서 동기 Future의 결과를 대기
    - import 중에 풀을 생성해 자식에서 같은 코드를 다시 실행
    - I/O와 계산의 병목을 측정하기 전에 작업자 수를 늘림

대기열에 상한을 두는 방법은 [07강 큐·흐름 제어·종료](bounded-queues-and-shutdown.md)에서 이어집니다.

## 더 읽기

- [concurrent.futures · Executor 인터페이스](https://docs.python.org/3.12/library/concurrent.futures.html#executor-objects)
- [concurrent.futures · ProcessPoolExecutor](https://docs.python.org/3.12/library/concurrent.futures.html#processpoolexecutor)
- [multiprocessing · 시작 방식](https://docs.python.org/3.12/library/multiprocessing.html#contexts-and-start-methods)
- [threading · GIL과 성능](https://docs.python.org/3.14/library/threading.html#gil-and-performance-considerations)
