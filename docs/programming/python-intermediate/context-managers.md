# 10. 컨텍스트 매니저

예상 소요 50분 · 선행 지식 중급 09강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    파일을 쓰는 구간을 with에 넣고 정상 종료와 예외 발생 모두에서 정리 순서를 확인합니다.

## 이번 강의의 목표

- with의 진입, 본문, 종료와 예외 전파를 설명한다.
- contextmanager와 try/finally로 파일 수명을 정한다.
- ExitStack으로 개수가 동적인 자원을 역순으로 정리한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
from io import StringIO

with StringIO("Title\n") as document:
    lines = iter(document)
    print(next(lines).strip())
print(document.closed)
```

`with`를 나온 뒤 변수 `lines`로 다음 줄을 읽을 수 있을까요?

## 이론 1. with의 진입과 종료

`with manager as value`는 매니저의 `__enter__`가 반환한 값을 `value`에 바인딩합니다. 진입이 성공하면 정상 종료와 예외 종료에서 모두 `__exit__`가 호출됩니다. 정상 종료에는 예외 인자 세 개가 모두 `None`입니다. 예외가 블록 밖으로 나가려 하면 예외의 타입, 값, 트레이스백이 전달됩니다. 그때 `__exit__`가 참으로 평가되는 값을 반환하면 예외를 억제합니다.

예측 코드에서는 `Title`과 `True`를 출력합니다. `lines`가 가리키는 스트림은 닫혔으므로 블록 밖에서 `next(lines)`를 호출하면 `ValueError`가 납니다. 문서 검사 CLI에서는 지연 검사 결과를 파일의 `with` 블록 안에서 소비하거나, 필요한 결과만 저장해 밖으로 넘깁니다.

!!! warning "흔한 오해"
    `__enter__`가 예외를 일으키면 그 매니저의 `__exit__`는 호출되지 않습니다. 진입 중 이미 확보한 자원은 진입 코드가 정리해야 합니다.

## 이론 2. contextmanager로 정리 코드 쓰기

`@contextmanager`를 붙인 제너레이터 함수는 `yield`를 한 번 수행합니다. `yield` 전에는 자원을 준비하고, 내보낸 값은 `as` 대상에 전달됩니다. 본문이 끝나면 제너레이터가 다시 진행합니다. 본문에서 밖으로 나온 예외는 `yield` 지점에 다시 발생하므로, `finally`에 둔 정리 코드는 그 경우에도 실행됩니다.

예제의 `open_document`는 실습을 위해 파일 소유권을 보여 줍니다. 파일만 열고 닫는 곳에서는 내장 `open` 그 자체를 `with`에 사용할 수 있습니다. 예제의 대체 제목은 파일이 정리된 뒤 바깥에서 제목 누락 예외를 받아 결정합니다.

!!! warning "흔한 오해"
    제너레이터에서 본문의 예외를 잡고 기록만 한 뒤 끝내면 예외가 억제됩니다. 호출자에게 실패를 전달하려면 잡은 예외를 다시 올립니다.

## 이론 3. ExitStack으로 부분 진입 실패 정리

함께 비교할 문서 수를 실행 시점에 알게 된다면 `with ExitStack() as stack` 안에서 `stack.enter_context(open_document(path))`를 문서마다 호출할 수 있습니다. 성공한 진입만 종료 동작이 등록됩니다. 뒤의 파일을 열지 못하면, 스택을 빠져나가면서 이미 등록한 파일을 역순으로 닫습니다.

`ExitStack.callback`에 등록한 일반 콜백도 역순으로 호출됩니다. 이 콜백은 예외 정보를 받지 않으며 예외를 억제할 수 없습니다. 개별 문서를 순차 검사하는 CLI 경로라면 파일마다 `with`를 사용해 동시에 열어 두는 파일 수를 줄일 수 있습니다.

!!! warning "흔한 오해"
    등록한 자원을 정리하려면 with 블록을 벗어나거나 스택을 명시적으로 닫습니다. 스택 객체가 사라지는 시점에 의존하지 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/context-managers/demo.py
```

```python
--8<-- "examples/python-intermediate/context-managers/demo.py"
```

```text
--8<-- "examples/python-intermediate/context-managers/demo.expected"
```

합성 문서는 임시 디렉터리에 만들고 실행이 끝날 때 디렉터리까지 정리합니다. 첫 블록에서는 제목을 얻은 뒤 파일이 닫힙니다. 두 번째 블록은 `MissingTitleError`가 발생하지만 `finally`에서 파일을 닫습니다. 바깥 처리기가 그 예외를 받아 실패 이유를 출력합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/context-managers/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/context-managers/practice_starter.py"
```

### 실습 1. 열려 있는 동안 제목 읽기

`first_title`에서 파일을 열고 첫 제목을 반환하세요. 반환 직후 파일이 닫히는 이유를 말해 보세요.

??? success "해설"
    `with open_document(path) as document` 안에서 `return require_title(document)`를 실행하면 반환 전에 컨텍스트가 종료됩니다.

### 실습 2. 여러 문서의 수명을 함께 관리하기

`read_titles`를 구현하세요. 두 번째 경로에서 열기가 실패해도 첫 파일을 닫아야 합니다.

??? success "해설"
    `ExitStack`의 `enter_context`로 파일을 차례로 열고 스택 블록 안에서 모든 제목을 읽습니다. 뒤의 열기가 실패하면 앞서 성공한 컨텍스트가 정리됩니다.

### 실습 3. 제목 누락에서만 복구하기

`title_or_placeholder`에서 빈 파일에는 `(untitled)`를 반환하세요. 없는 파일의 오류도 확인하세요.

??? success "해설"
    `first_title` 호출에서 발생한 `MissingTitleError`만 처리합니다. `FileNotFoundError`와 인코딩 오류는 호출자에게 전달됩니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/context-managers/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/context-managers/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/context-managers/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. with의 as 변수에 어떤 값이 들어오나요?"
    ??? success "정답과 해설"
        `__enter__`의 반환값입니다. 제너레이터 기반 매니저에서는 `yield`가 내보낸 값입니다.

??? question "Q2. with 본문에서 예외가 나면 파일을 언제 닫나요?"
    ??? success "정답과 해설"
        진입에 성공했으므로 블록을 나갈 때 정리가 실행됩니다. 예제에서는 그 뒤 바깥 처리기가 제목 누락을 받습니다.

??? question "Q3. 파일 열기 자체가 실패하면 그 매니저의 종료 메서드가 실행되나요?"
    ??? success "정답과 해설"
        해당 매니저의 진입이 완료되지 않아 그 종료 메서드는 호출되지 않습니다.

??? question "Q4. ExitStack에서 두 곳의 진입에 성공한 뒤 세 번째가 실패하면 종료 순서는 무엇인가요?"
    ??? success "정답과 해설"
        이미 등록된 두 번째와 첫 번째의 종료 동작을 차례로 실행합니다.

??? question "Q5. 파일에서 만든 지연 이터레이터를 with 밖으로 넘겨도 계속 읽을 수 있나요?"
    ??? success "정답과 해설"
        원본 파일이 닫히면 다음 읽기가 실패합니다. 읽기까지 블록 안에 두거나 블록 안에서 필요한 결과를 저장합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. as는 진입 메서드가 반환한 값을 받는다.
    2. 진입 후에는 정상 경로와 예외 경로에서 종료 처리가 실행된다.
    3. contextmanager에서 yield의 양쪽에 초기화와 정리를 배치한다.
    4. ExitStack은 등록한 종료 동작을 역순으로 실행한다.
    5. 지연된 파일 읽기는 파일이 열려 있는 범위에서 소비한다.

!!! failure "가장 흔한 실수 3가지"
    - 파일을 닫은 뒤 파일 이터레이터를 계속 읽음
    - contextmanager의 yield에서 전달된 예외를 의도 없이 억제
    - 여러 파일을 열면서 부분 실패의 정리를 누락

[11. 예외 경계와 복구](exception-boundaries.md)에서는 자원을 정리한 뒤 문서 한 건의 실패를 어떻게 전달하고 다음 파일로 넘어갈지 정합니다.

## 더 읽기

- [언어 레퍼런스 · with 문](https://docs.python.org/3.12/reference/compound_stmts.html#the-with-statement)
- [contextlib · contextmanager](https://docs.python.org/3.12/library/contextlib.html#contextlib.contextmanager)
- [contextlib · ExitStack](https://docs.python.org/3.12/library/contextlib.html#contextlib.ExitStack)
