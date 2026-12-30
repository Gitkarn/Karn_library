# 04. 코루틴과 이벤트 루프

예상 소요 55분 · 선행 지식 중급 09·11·15강, 심화 03강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    코루틴 생성, 작업 예약, 대기와 재개를 나누고 이벤트나 결과로 진행 조건을 확인합니다.

## 이번 강의의 목표

- 코루틴 객체, Task, Future의 역할을 구분한다.
- 이벤트 루프의 협력적 실행에서 코드가 언제 대기하는지 설명한다.
- 동기 파일 읽기를 루프 스레드 밖으로 옮기고 문서별 읽기 오류 다음에도 검사를 계속한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import asyncio
async def scan():
    print("검사 시작")
coroutine = scan()
print("코루틴 생성")
asyncio.run(coroutine)
```

검사 시작은 코루틴을 만드는 줄과 `asyncio.run()`을 호출하는 줄 중 언제 출력될까요?

## 이론 1. 코루틴을 만들고 실행하는 경계

`async def`로 정의한 함수를 호출하면 코루틴 객체를 만들고 본문 실행은 이후로 미룹니다. 예측 코드에서는 '코루틴 생성' 다음에 '검사 시작'이 나옵니다. 동기 스크립트 진입점에서 `asyncio.run(main())`을 사용하면 루프를 실행하고 종료 시 닫습니다. 이미 같은 스레드에서 루프가 실행 중이라면 현재 코루틴 안에서 `await main()`처럼 기다립니다.

`await scan()`은 현재 Task 안에서 scan을 진행하고 결과나 예외를 받습니다. `asyncio.create_task(scan())`는 별도의 Task에 코루틴을 맡깁니다. 여러 작업을 예약했다면 나중에 결과를 기다릴 수 있도록 Task 참조를 유지하세요. Future는 나중에 값이나 오류가 채워지는 결과 표현이고 `await` 대상이 될 수 있습니다. Task도 기다릴 수 있으며, 코루틴을 실제로 실행하면서 완료 결과를 제공합니다.

!!! warning "흔한 오해"
    `async def` 호출만 남겨 두면 검사가 수행되지 않습니다. 다른 곳에 넘겨 실행하거나 직접 기다릴 코루틴만 만들고, 이미 도는 루프에 `asyncio.run`을 중첩하지 마세요.

## 이론 2. 이벤트 루프가 다른 일을 할 수 있는 때

한 이벤트 루프 스레드는 한 번에 하나의 Task 또는 콜백을 실행합니다. Task가 아직 결과가 없는 Future를 기다리며 중단되면 루프는 실행 가능한 다른 Task나 콜백을 처리하고 I/O를 기다릴 수 있습니다. 기다린 결과가 준비되면 중단된 Task가 다시 실행될 수 있습니다. `await`가 문장에 등장하더라도 대상이 즉시 완료되면 다른 Task에 실행 기회가 생긴다는 보장은 없습니다.

예제는 `ready`와 `release`라는 두 `asyncio.Event`로 관계를 표현합니다. 검사 작업은 먼저 `ready.set()`으로 준비를 알리고, 처음에 내려가 있는 `release`의 `wait()`에서 대기합니다. 호출자는 준비 신호를 확인한 후에만 `release`를 설정합니다. `create_task` 직후 무엇이 먼저 실행됐는지 추측할 필요 없이, `release`를 신호하기 전에는 검사가 완료될 수 없음을 확인합니다.

!!! warning "흔한 오해"
    `sleep`의 길이를 늘려 다른 작업이 끝났다고 가정하면 부하나 실행 환경에 따라 검사가 달라질 수 있습니다. Task의 완료나 이벤트의 상태를 기다리세요.

## 이론 3. 동기 읽기를 옮기고 검사 규칙을 유지하기

[중급 문서 검사 CLI](../python-intermediate/document-check-cli.md)는 UTF-8 입력을 읽고 `check_lines`로 줄 규칙을 적용합니다. 루프 스레드에서 `Path.read_text()` 또는 오래 걸리는 동기 계산을 호출하면 그 호출이 돌아올 때까지 같은 스레드에서 다른 Task를 실행할 수 없습니다. 동기 파일 I/O를 예제처럼 `await asyncio.to_thread(path.read_text, encoding="utf-8")`로 넘기면 실행기 스레드가 읽고 루프는 결과를 기다립니다. 괄호를 붙여 `path.read_text(...)`를 먼저 평가하면 호출이 루프 스레드에서 일어나므로 함수 자체를 넘깁니다.

실습은 `run_path`로 `check_lines`를 가져옵니다. 중급 CLI의 `__main__` 진입점은 이때 실행되지 않습니다. `scan_files`는 파일 경로만 받아 순서대로 읽고, 읽기 실패는 기록한 뒤 다음 문서에 중급의 검사 규칙을 적용합니다.

!!! warning "흔한 오해"
    `to_thread`로 개별 읽기를 넘긴 뒤 루프에서 순서대로 기다리면 그 파일 읽기는 한 번에 하나씩 진행됩니다. 이 형태의 목적은 기다리는 동안 루프가 다른 작업을 실행할 수 있게 하는 것입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/coroutines-and-event-loop/demo.py
```

```python
--8<-- "examples/python-advanced/coroutines-and-event-loop/demo.py"
```

```text
--8<-- "examples/python-advanced/coroutines-and-event-loop/demo.expected"
```

검사 작업의 대기와 재개 사이에 호출자가 한 줄을 기록합니다. `Event` 두 개로 순서를 제한하므로 출력 비교에 경과 시간이나 실행기 순서를 사용할 필요가 없습니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/coroutines-and-event-loop/practice_starter.py
```

```python
--8<-- "examples/python-advanced/coroutines-and-event-loop/practice_starter.py"
```

### 실습 1. UTF-8 읽기를 실행기로 넘기기

`read_file`에서 `Path.read_text`를 `asyncio.to_thread`에 넘겨 보세요. 잘못된 바이트가 들어 있는 파일은 어떤 예외를 일으키는지 확인하세요.

??? success "해설"
    바운드 메서드 `path.read_text`와 키워드 `encoding='utf-8'`을 함께 넘깁니다. `await`하는 곳에서 디코딩 실패를 받을 수 있습니다.

### 실습 2. 실패한 경로 뒤에서도 반복하기

없는 경로, UTF-8이 깨진 경로, 정상 경로 순으로 처리하세요. 파일 읽기 오류와 UTF-8 오류를 구별하고 각각 다음 경로로 넘어가세요.

??? success "해설"
    `try`는 읽기에만 걸고 `OSError`와 `UnicodeDecodeError`를 따로 기록합니다. 오류가 나는 문서는 본문 검사로 전달하지 않습니다.

### 실습 3. 중급 규칙으로 후속 문서 검사하기

정상 문서의 `'제목 '` 줄을 한도 2로 검사하세요. 줄 끝 공백과 너비 초과를 입력 순서대로 기록하고 오류 목록에는 실패한 두 경로만 남기는지 확인하세요.

??? success "해설"
    정상적으로 읽은 텍스트에 `splitlines()`를 적용해 `check_lines`에 맡깁니다. 임시 경로의 전체 문자열 대신 파일 이름만 결과에 사용해 실행마다 같은 출력을 얻습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/coroutines-and-event-loop/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/coroutines-and-event-loop/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/coroutines-and-event-loop/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. async def로 정의한 함수 value를 호출하면 곧바로 출력이 생기나요?"
    ??? success "정답과 해설"
        호출은 코루틴 객체를 준비합니다. 이 예제에서 `await coroutine`이 본문을 실행해 기록과 결과를 얻습니다.

??? question "Q2. 이미 결과가 채워진 Future를 await하면 무엇을 얻나요?"
    ??? success "정답과 해설"
        저장된 결과 값을 받습니다. 이 대기는 다른 Task에 반드시 순서를 넘겨주는 지점이 아닙니다.

??? question "Q3. ready를 받은 뒤 release 전이면 작업이 끝날 수 있나요?"
    ??? success "정답과 해설"
        이 예제에서 검사는 release를 기다려야 반환할 수 있습니다. 두 이벤트가 이 순서를 정합니다.

??? question "Q4. 중첩 asyncio.run이 실패하면 만들어 둔 코루틴은 어떻게 정리하나요?"
    ??? success "정답과 해설"
        중첩 호출은 `RuntimeError`를 냅니다. 시험에서 미리 만든 코루틴은 `finally`에서 닫고, 현재 루프 안에서는 새 코루틴을 `await`합니다.

??? question "Q5. to_thread에 넘긴 함수의 스레드 ID는 루프와 같은가요?"
    ??? success "정답과 해설"
        실행기 스레드에서 실행되므로 예제에서 루프 스레드와 다른 ID를 얻습니다. 검사는 ID가 서로 다르다는 사실만 확인합니다.

```bash
python3 examples/python-advanced/coroutines-and-event-loop/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 코루틴 함수 호출은 실행할 코루틴 객체를 만든다.
    2. `asyncio.run`은 동기 진입점에서 루프를 관리한다.
    3. `create_task`로 예약한 작업의 완료는 Task를 기다려 확인한다.
    4. Event로 진행 조건을 연결하고 `await`의 즉시 완료 가능성을 고려한다.
    5. 동기 I/O를 실행기에 넘겨도 기존 입력·오류 계약을 유지할 수 있다.

!!! failure "가장 흔한 실수 3가지"
    - 코루틴을 만든 뒤 실행할 경로를 두지 않음
    - 루프 스레드에서 블로킹 읽기를 직접 호출
    - 시간 차이나 예약 직후의 진행 순서를 단언

여러 검사를 함께 실행할 때의 실패 전파와 자원 정리는 [05강 TaskGroup·취소·시간 제한](task-groups-and-cancellation.md)에서 이어집니다.

## 더 읽기

- [asyncio · 코루틴, Task와 Future](https://docs.python.org/3.12/library/asyncio-task.html#awaitables)
- [asyncio · 스레드에서 실행하기](https://docs.python.org/3.12/library/asyncio-task.html#asyncio.to_thread)
- [asyncio · 프로그램 진입점](https://docs.python.org/3.12/library/asyncio-runner.html#asyncio.run)
- [asyncio · 동기화 도구 Event](https://docs.python.org/3.12/library/asyncio-sync.html#asyncio.Event)
