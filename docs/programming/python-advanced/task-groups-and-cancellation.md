# 05. TaskGroup·취소·시간 제한

예상 소요 60분 · 선행 지식 중급 13·15강, 심화 04강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    같은 작업 묶음의 수명을 TaskGroup으로 묶고 호출자가 결과를 받기 전에 취소된 작업의 정리가 끝나는지 확인합니다.

## 이번 강의의 목표

- 여러 검사 작업을 한 그룹에 넣고 작업 실패가 다른 작업과 호출자에게 어떻게 전파되는지 설명한다.
- 취소를 전달하면서 `with`와 `finally`로 작업의 자원을 정리한다.
- 기한 만료를 경계 밖에서 처리하고 새 문서로 중급 검사 규칙을 다시 적용한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

검사 작업 A가 문서 스트림을 열고 입력 신호를 기다립니다. 같은 그룹의 B가 설정 오류를 발견하고 `ValueError`를 냅니다. 호출자가 오류를 받는 시점에는 A의 스트림이 닫혀 있을까요? A의 대기를 끝낼 신호를 아무도 보내지 않는다면 어떻게 될까요?

## 이론 1. 작업 묶음의 실패와 완료

`async with asyncio.TaskGroup() as group` 안에서 `group.create_task(coro)`로 관련 작업을 시작합니다. 정상적으로 블록을 빠져나가면 그룹은 모든 Task를 기다립니다. 작업 하나가 `CancelledError` 이외의 예외로 실패하면 그룹은 남아 있는 작업을 취소하고 종료를 기다립니다. 그룹 본문도 아직 실행 중이면 해당 Task를 취소해 본문의 대기를 끝냅니다. 이 내부 취소는 그룹 경계에서 그대로 보고하는 실패가 아닙니다.

기다림이 끝나면 일반 예외는 `ExceptionGroup`으로 전달될 수 있습니다. 예제의 `except* ValueError`는 그룹에서 해당 타입에 맞는 예외를 받습니다. 맞지 않는 오류는 호출자에게 계속 전파됩니다. `KeyboardInterrupt`와 `SystemExit`에는 그룹이 정리한 뒤 원래 예외를 다시 올리는 특별 규칙이 있습니다.

!!! warning "흔한 오해"
    그룹에서 관리하는 것은 그룹에 등록한 Task입니다. 작업에서 별도 `asyncio.create_task()`를 호출하면 그 별도 작업의 종료 책임도 설계해야 합니다.

## 이론 2. 취소 요청 뒤 자원 정리

`Task.cancel()`을 호출하면 다음에 취소를 전달할 수 있는 시점에 그 Task 내부에서 `asyncio.CancelledError`가 발생하도록 요청합니다. 예제에서는 신호를 기다리는 `await`에서 오류가 전달됩니다. 작업 안에서 `with`로 열어 둔 자원을 닫고, 추가 정리는 `finally`에 둡니다. 취소를 명시적으로 잡아야 한다면 정리 뒤 다시 올려 상위 경계가 취소를 처리하게 합니다. 이 예외는 `BaseException` 계열이라 일반적인 `except Exception`으로 잡히지 않습니다.

예제에서 A는 스트림을 연 다음 `ready`를 설정하고 끝나지 않은 Event를 기다립니다. B는 그 신호 이후에만 실패합니다. 호출자가 예외 그룹을 받았을 때 A의 취소 완료와 정리 기록을 확인할 수 있습니다. 두 작업의 상대적인 시작 순서나 지연 시간을 재지 않아도 실패 시점의 조건을 확인할 수 있습니다.

!!! warning "흔한 오해"
    `cancel()`이 반환된 순간에 정리가 끝났다고 가정하면 자원을 아직 사용하는 작업과 충돌할 수 있습니다. 그룹 종료 또는 취소된 Task의 완료까지 기다리세요.

## 이론 3. 시간 제한은 어느 범위를 감싸는가

`asyncio.timeout(seconds)`는 블록의 실행을 제한합니다. 기한이 지나면 그 블록을 실행 중인 Task를 취소하고, 해당 제한으로 생긴 취소가 경계를 벗어날 때 `TimeoutError`로 바뀝니다. 예제에서는 시간 제한이 그룹 전체를 감싸므로 호출자가 바깥에서 `TimeoutError`를 받을 때 그룹은 이미 자식 Task의 정리를 기다렸습니다. 예산보다 정리가 더 오래 걸릴 수 있습니다.

실습은 [중급 CLI](../python-intermediate/document-check-cli.md)의 `check_lines`에 줄 목록과 너비를 넘깁니다. 테스트에서는 열린 스트림들이 대기 중임을 확인한 뒤 현재 루프 시계보다 앞선 기한으로 제한을 다시 예약하여 다음 루프 차례에 만료되게 합니다. 프로그램에 적용할 때는 예를 들어 `asyncio.timeout(예산)`으로 전체 묶음의 실제 예산을 정할 수 있습니다.

!!! warning "흔한 오해"
    만료를 처리하는 `except TimeoutError`는 제한 블록 밖에 둡니다. 안쪽까지 전달되는 것은 취소이며, 이를 삼키면 그룹과 시간 제한의 동작을 방해할 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/task-groups-and-cancellation/demo.py
```

```python
--8<-- "examples/python-advanced/task-groups-and-cancellation/demo.py"
```

```text
--8<-- "examples/python-advanced/task-groups-and-cancellation/demo.expected"
```

그룹이 장애를 보고하는 분기에서 읽기 작업의 정리 기록을 확인합니다. 실제 줄 검사는 실습에서 중급 규칙으로 연결합니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/task-groups-and-cancellation/practice_starter.py
```

```python
--8<-- "examples/python-advanced/task-groups-and-cancellation/practice_starter.py"
```

### 실습 1. 준비 신호와 정리 연결하기

스트림 관리 블록을 연 뒤 문서별 준비 신호를 올리세요. 해제 신호 전에는 줄 규칙을 호출하지 않게 하세요.

??? success "해설"
    `with document:` 안에서 준비를 알리고 해제 신호를 기다립니다. 대기 중 취소되어도 컨텍스트 관리자가 스트림을 닫습니다.

### 실습 2. 열린 문서가 있는 상태에서 시간 제한 만료시키기

그룹을 시간 제한 안에 두고 모든 준비 신호를 기다리세요. 실패를 재현할 때는 과거 기한을 예약하고 호출부에서 어떤 예외가 나오는지 확인하세요.

??? success "해설"
    `asyncio.timeout(None)`으로 시작해 `deadline.reschedule(loop.time() - 1)`를 호출합니다. 해제 신호를 그대로 두면 그룹 종료 중 취소가 작동하며, 바깥의 `except TimeoutError`에서 스트림 두 개가 닫혔는지 검사할 수 있습니다.

### 실습 3. 정상 입력으로 배치 다시 실행하기

새 스트림으로 같은 검사를 다시 실행하세요. 너비 한도 2에서 첫 문서는 위반 두 개, 둘째 문서는 빈 결과인지 확인하세요.

??? success "해설"
    정상 경로에서는 해제 신호를 올린 뒤 그룹 종료까지 기다립니다. Task 참조를 입력 순으로 보관하면 실행 순서가 달라도 결과의 문서 순서를 지킬 수 있습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/task-groups-and-cancellation/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/task-groups-and-cancellation/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/task-groups-and-cancellation/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 작업 B의 ValueError는 어디에서 받나요?"
    ??? success "정답과 해설"
        그룹 바깥의 `except* ValueError`가 예외 그룹에서 설정 오류를 받습니다.

??? question "Q2. 그때 대기하던 A는 어떤 상태인가요?"
    ??? success "정답과 해설"
        그룹이 취소와 종료를 기다렸으므로 A는 취소 완료 상태이고 정리 기록도 읽을 수 있습니다.

??? question "Q3. Task를 직접 취소한 뒤 어떻게 확인하나요?"
    ??? success "정답과 해설"
        `cancel()`을 요청하고 Task를 await합니다. 내부 정리가 실행되고 호출부에서 `CancelledError`를 받을 수 있습니다.

??? question "Q4. 시간 제한을 감싼 블록의 바깥에서는 어떤 예외인가요?"
    ??? success "정답과 해설"
        그 제한 자체가 일으킨 취소가 블록을 빠져나가면 바깥에서 `TimeoutError`로 처리합니다.

??? question "Q5. 시간 초과를 처리한 호출자가 검사를 다시 실행할 수 있나요?"
    ??? success "정답과 해설"
        새 스트림을 준비해 새 그룹을 열면 됩니다. 이미 닫힌 스트림의 내용을 다시 읽지 않습니다.

```bash
python3 examples/python-advanced/task-groups-and-cancellation/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 그룹에 등록한 Task의 완료를 한 경계에서 기다린다.
    2. 일반 작업 실패는 형제를 취소하고 예외 그룹으로 전달한다.
    3. Event로 취소 전제 조건을 만들고 `with`와 `finally`로 정리한다.
    4. 시간 제한을 적용할 범위를 정하고 바깥에서 만료를 처리한다.
    5. 복구 경로에서는 새 자원으로 기존 검사 규칙을 다시 적용한다.

!!! failure "가장 흔한 실수 3가지"
    - 개별 Task의 참조와 종료 책임을 놓침
    - 취소 예외를 잡은 뒤 정상 완료처럼 처리
    - 경과 시간이나 시작 순서로 정리 완료를 판단

파일 읽기처럼 동기 호출의 실행 위치는 [06강 스레드·프로세스·실행기](threads-processes-and-executors.md)에서 살펴봅니다.

## 더 읽기

- [asyncio · TaskGroup](https://docs.python.org/3.12/library/asyncio-task.html#task-groups)
- [asyncio · 작업 취소](https://docs.python.org/3.12/library/asyncio-task.html#task-cancellation)
- [asyncio · Timeouts](https://docs.python.org/3.12/library/asyncio-task.html#timeouts)
- [Python 언어 참조 · except*](https://docs.python.org/3.12/reference/compound_stmts.html#except-star)
