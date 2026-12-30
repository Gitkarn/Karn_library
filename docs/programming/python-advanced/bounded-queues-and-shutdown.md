# 07. 큐·흐름 제어·종료

예상 소요 65분 · 선행 지식 중급 15강, 심화 05·06강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    큐가 가득 찼을 때 입력 생산을 늦추고, 평소의 처리 완료와 오류로 인한 중단에 각각 종료 경로를 둡니다.

## 이번 강의의 목표

- 큐의 용량과 작업자 수를 구분해 흐름을 제어한다.
- 종료 신호와 `task_done`, `join`의 관계를 설명한다.
- 문서별 읽기 오류를 보고서에 남기고 예상 밖의 오류는 호출자에게 전달한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

용량 1인 큐가 가득 차서 생산자가 두 번째 `put()`을 기다립니다. 소비자가 첫 문서를 가져오는 순간과 문서 검사를 마치는 순간 중 생산자는 언제 다시 진행할 수 있을까요?

## 이론 1. 대기열 상한과 생산자의 대기

`asyncio.Queue(maxsize=1)`에 이미 항목이 있으면 다음 `await queue.put(item)`은 빈자리가 날 때까지 대기합니다. 소비자가 `get()`으로 항목을 꺼내면 빈자리를 만들 수 있습니다. 이때 문서 검사는 막 시작했을 수 있습니다. 생산 루프가 넣기 완료를 기다린 뒤 다음 입력을 요청하면 하류의 처리 능력에 맞춰 상류의 속도가 줄어듭니다. 이 제어를 역압력(backpressure)이라고 합니다.

`maxsize`는 큐에서 대기하는 항목 수의 상한입니다. 작업자는 큐 밖에서 각각 항목 하나를 처리할 수 있고 생산자도 큐에 넣으려는 입력 하나를 보유할 수 있습니다. 본문이나 결과를 다른 리스트에 계속 쌓으면 그 데이터에 별도의 메모리가 필요합니다. 답안은 경로를 큐에 넣고 최종 보고를 위해 결과를 모읍니다. 큰 문서는 본문과 출력 버퍼에도 상한을 정합니다.

!!! warning "흔한 오해"
    기본값 `maxsize=0`은 용량을 제한하지 않습니다. 여러 스레드에서 같은 `asyncio.Queue`를 직접 변경하지 말고 해당 이벤트 루프의 작업 간에 사용하세요.

## 이론 2. 정상 종료와 미완료 항목

큐에 넣은 항목마다 미완료 항목이 하나 늘고 `task_done()`을 호출할 때 하나씩 줄어듭니다. `queue.join()`은 미완료 항목 수가 0이 될 때 반환합니다. 작업자는 성공적으로 `get()`한 항목에만 정리 호출을 짝지어야 합니다. `get()` 다음에 `try`를 두고 `finally`에서 `task_done()`을 호출하면 작업 실패, 취소, 종료 신호에서도 가져온 항목을 한 번만 정리합니다.

실습에서는 실제 경로와 혼동되지 않는 객체 `STOP`을 종료 신호로 사용합니다. 생산을 마치면 큐의 끝에 작업자당 하나씩 넣습니다. `join()`으로 처리 수를 확인하고 TaskGroup을 벗어나면서 모든 작업자의 반환을 확인합니다. 종료 신호 없이 작업자가 빈 큐를 기다리면 `join()`이 반환하더라도 작업자는 살아 있을 수 있습니다. 이 패턴은 Python 3.12에서도 실행됩니다. Python 3.13 이상에는 `Queue.shutdown()`도 있으며, 즉시 종료 옵션은 평소의 처리 완료 의미를 약화시킬 수 있습니다.

!!! warning "흔한 오해"
    `queue.empty()`가 참이어도 작업자가 이미 꺼낸 문서를 검사 중일 수 있습니다. 처리 완료 확인에는 미완료 항목 수와 작업자 종료를 사용합니다.

## 이론 3. 읽기 오류와 묶음 실패

[중급 CLI](../python-intermediate/document-check-cli.md)처럼 파일 읽기와 디코딩 오류는 경로별 결과로 모읍니다. 입력 생산이나 검사 규칙에서 예상 밖의 예외가 발생하면 TaskGroup의 경계로 전파합니다. 작업자 오류는 `put()`에서 대기하는 생산 본문까지 깨우고, 생산자 오류는 `get()` 또는 검사 중인 작업자를 취소합니다. 실패 뒤에는 큐에 남긴 미처리 항목이 있을 수 있습니다. 생산, 종료 신호 삽입, `join()`을 그룹 안에 두고, 실패를 처리한 뒤에는 새 큐로 다시 시도합니다.

FIFO는 꺼내는 순서를 정합니다. 작업자가 여럿이면 꺼낸 문서의 완료 순서가 입력 순서와 다를 수 있습니다. 각 경로에 입력 번호를 붙여 결과를 모은 후 그 번호 순으로 보고하면 중급 CLI의 보고 순서를 유지할 수 있습니다.

!!! warning "흔한 오해"
    실패를 잡아서 그룹 밖에서 기존 큐의 `join()`을 무조건 기다리면 미처리 항목을 소비할 작업자가 없어 멈출 수 있습니다. 실패 경로에서는 그룹의 종료를 확인하고 오류를 호출부로 전달하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/bounded-queues-and-shutdown/demo.py
```

```python
--8<-- "examples/python-advanced/bounded-queues-and-shutdown/demo.py"
```

```text
--8<-- "examples/python-advanced/bounded-queues-and-shutdown/demo.expected"
```

생산자가 두 번째 `put()` 앞에서 신호를 올립니다. 첫 항목을 꺼내기 전에는 생산이 대기하고 꺼낸 뒤에 재개됩니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/bounded-queues-and-shutdown/practice_starter.py
```

```python
--8<-- "examples/python-advanced/bounded-queues-and-shutdown/practice_starter.py"
```

### 실습 1. 문서 하나의 검사 결과 만들기

정상, 파일 부재, 바이트가 깨진 경로를 준비해 각 문서의 결과를 `(이름, 위반, 오류)`로 만드세요.

??? success "해설"
    읽기는 스레드에 맡기고, 읽기만 예외 처리로 감쌉니다. 읽기에 성공한 경우에는 `check_lines`로 검사하고 발견한 줄 번호와 메시지를 보관합니다.

### 실습 2. 작업자와 미완료 항목 정리하기

작업자가 큐 항목 처리, 종료 신호 수신, 검사 예외의 각 경우에 미완료 수를 어떻게 변경하는지 확인하세요.

??? success "해설"
    `get()` 성공 뒤 `try/finally`를 시작하고 종료 신호에서도 `task_done()`을 호출합니다. 정상 경로에만 생산 종료 후 작업자 수만큼 `STOP`을 넣고 미완료 수가 0이 될 때까지 기다립니다.

### 실습 3. 가득 찬 큐에서 검사 실패시키기

작업자 하나와 용량 1로 첫 검사를 대기시키고 두 번째 경로를 넣으세요. 세 번째 넣기를 시도할 때 첫 검사를 실패시킨 뒤 새 큐에서 정상 결과를 받아 보세요.

??? success "해설"
    퀴즈 검사의 입력 제너레이터는 세 번째 경로를 건네기 직전에 신호를 올립니다. 그룹은 차단된 생산자를 취소하고 `RuntimeError`를 전달합니다. 호출자는 `aclosing`으로 중단된 입력을 닫고 새 큐로 계속합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/bounded-queues-and-shutdown/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/bounded-queues-and-shutdown/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/bounded-queues-and-shutdown/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 큐가 가득 차면 다음 put은 언제 진행할 수 있나요?"
    ??? success "정답과 해설"
        소비자가 항목을 꺼내 빈자리를 만들면 진행할 수 있습니다. 처리 완료는 이후에 올 수 있습니다.

??? question "Q2. 입력이 비어 있으면 작업자를 어떻게 종료하나요?"
    ??? success "정답과 해설"
        정상 생산이 끝난 것으로 보고 작업자 수만큼 종료 신호를 넣습니다. 받은 종료 신호도 미완료 수에서 뺍니다.

??? question "Q3. 작업자 실패로 남은 항목이 있을 때 기존 join을 다시 기다려야 하나요?"
    ??? success "정답과 해설"
        실패 예외를 호출자에게 전파하고 이전 큐를 버립니다. 필요하면 새 큐를 만들어 재실행합니다.

??? question "Q4. 입력 생산 자체가 실패하면 작업 중인 소비자는 어떻게 되나요?"
    ??? success "정답과 해설"
        생산 본문이 예외로 그룹을 벗어나면 그룹이 작업자를 취소하고 정리까지 기다립니다.

??? question "Q5. 두 번째 검사가 먼저 끝나도 입력 순으로 어떻게 보고하나요?"
    ??? success "정답과 해설"
        입력 번호를 함께 전달하고 처리 결과를 번호에 저장합니다. 출력할 때 첫 입력부터 조회합니다.

```bash
python3 examples/python-advanced/bounded-queues-and-shutdown/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 양의 큐 상한과 고정 작업자 수를 함께 정한다.
    2. `put()`을 기다린 뒤 다음 입력을 요청한다.
    3. 받은 모든 항목에 `task_done()`을 한 번씩 짝짓는다.
    4. 작업자 그룹이 오류 전달과 취소 시 정리를 맡는다.
    5. 처리 완료와 보고 순서에 각각 필요한 정보를 보관한다.

!!! failure "가장 흔한 실수 3가지"
    - 큐의 상한을 전체 메모리 상한으로 해석
    - 종료 신호를 소비한 작업자의 `task_done()`을 생략
    - 실패 뒤 살아 있는 소비자 없이 `join()`을 기다림

같은 검사 결과를 유지하며 병목을 찾는 절차는 [08강 실행 시간 측정과 프로파일링](timing-and-profiling.md)에서 다룹니다.

## 더 읽기

- [asyncio · FIFO Queue와 작업 완료](https://docs.python.org/3.12/library/asyncio-queue.html#asyncio.Queue)
- [asyncio · Python 3.13 Queue.shutdown](https://docs.python.org/3.13/library/asyncio-queue.html#asyncio.Queue.shutdown)
- [asyncio · 그룹의 작업 취소와 오류 전파](https://docs.python.org/3.12/library/asyncio-task.html#asyncio.TaskGroup)
- [contextlib · aclosing](https://docs.python.org/3.12/library/contextlib.html#contextlib.aclosing)
