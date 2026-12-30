# 11. 예외 경계와 복구

예상 소요 50분 · 선행 지식 중급 10강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    원인을 보존한 문서 읽기 예외를 만들고, 복구할 수 있는 위치에서 해당 문서만 건너뜁니다.

## 이번 강의의 목표

- raise, raise from, raise from None의 전파와 표시 차이를 설명한다.
- 좁은 try와 else로 입력 읽기 실패와 보고서 출력 실패를 분리한다.
- 실패한 문서 뒤의 검사와 종료 상태를 확인한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
try:
    try:
        int("many")
    except ValueError as error:
        raise RuntimeError("invalid limit") from error
except RuntimeError as error:
    print(type(error.__cause__).__name__)
```

바깥 처리기가 받은 예외와 그 원인은 각각 어떤 타입일까요?

## 이론 1. 하위 예외를 호출자에게 연결하기

파일이 없어 열 수 없거나 바이트를 UTF-8로 해석할 수 없으면 검사할 문서 본문을 얻지 못합니다. `read_document`는 읽기에서 생긴 `OSError` 계열과 `UnicodeDecodeError`를 잡아 호출자가 처리할 수 있는 `DocumentReadError`로 바꿉니다. `raise DocumentReadError(...) from error`가 원본 오류를 `__cause__`에 저장합니다. 예측 예제의 바깥 처리기는 `RuntimeError`를 받고 `ValueError`를 출력합니다.

예외 처리 중 새 예외를 올리면 보통 기존 예외는 새 예외의 암시적 `__context__`가 됩니다. `from`으로 원인을 지정하면 기본 트레이스백이 직접 원인으로 표시합니다. 처리 중인 예외를 변경 없이 다시 올리려면 인자 없는 `raise`를 씁니다. `from None`은 기본 트레이스백에서 앞 예외의 표시를 억제하며, 암시적 컨텍스트 자체는 `__context__`에 남을 수 있습니다.

!!! warning "흔한 오해"
    raise from은 복구를 수행하지 않습니다. 이 문법은 예외 사이의 인과관계를 남깁니다.

## 이론 2. 복구 책임은 다음 동작을 정할 수 있는 호출자에게

문서 여러 개를 받는 CLI는 어떤 파일에서 실패했는지 알리고 다음 파일로 넘어갈 수 있습니다. 예제는 경로마다 `try`에서 본문을 읽고, `DocumentReadError`를 받으면 건너뛴 사실을 기록합니다. 읽기에 성공하면 `else`에서 줄 수를 보고합니다. `else` 안의 예외는 앞의 `except`에서 잡히지 않습니다.

파일 읽기와 결과 출력을 같은 `try`에서 잡으면 어디에서 실패했는지 구별하기 어렵습니다. 출력 채널이 끊겼다면 이후 문서를 처리해도 보고를 완성할 수 없으므로 예제는 출력 예외를 전파합니다. 권한이나 인코딩 오류를 어떤 정책으로 복구할지는 호출자가 결정합니다.

!!! warning "흔한 오해"
    광범위한 except로 모든 실패를 건너뛰면 출력 오류나 구현 결함도 입력 문제처럼 보일 수 있습니다.

## 이론 3. 부분 성공을 종료 상태에 반영하기

`run_checks`는 처리한 파일 중 읽지 못한 문서가 한 개라도 있으면 1, 모두 읽었으면 0을 반환합니다. 읽기 오류가 먼저 생겨도 뒤 문서는 검사합니다. 터미널에서는 최상위 진입점이 반환 상태를 `raise SystemExit(status)`로 넘길 수 있습니다. 이 강의의 데모는 파일 읽기 실패를 복구한 뒤 반환된 상태 숫자를 출력합니다.

잘못된 CLI 옵션처럼 검사 자체를 시작할 수 없는 실패는 입력을 검증하는 단계에서 처리합니다. [10강](context-managers.md)의 `with`와 `finally`는 파일을 사용하는 범위의 정리를 맡습니다. 파일을 건너뛸지 결정하는 처리는 파일 읽기가 끝나는 호출 경계에 둡니다.

!!! warning "흔한 오해"
    일부 문서를 검사했다는 사실을 전체 성공으로 보고하면, 호출한 스크립트가 누락된 파일을 알아채지 못할 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/exception-boundaries/demo.py
```

```python
--8<-- "examples/python-intermediate/exception-boundaries/demo.py"
```

```text
--8<-- "examples/python-intermediate/exception-boundaries/demo.expected"
```

깨진 UTF-8 파일에서 변환 예외의 원인을 확인합니다. 그다음 없는 파일과 깨진 파일을 연이어 건너뛰고 정상 문서를 읽습니다. 마지막 `status: 1`은 적어도 한 문서를 읽지 못했다는 CLI 정책을 나타냅니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/exception-boundaries/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/exception-boundaries/practice_starter.py"
```

### 실습 1. 정수 옵션 변환 오류 연결하기

`parse_limit`에서 정수가 아닌 입력을 `InvalidLimitError`로 변환하고 원인을 보존하세요. 음수도 거부하세요.

??? success "해설"
    `int(raw)`만 `try`로 둘러싸고, `ValueError`는 `raise InvalidLimitError(...) from error`로 연결합니다. 변환이 성공한 음수에는 별도로 범위 오류를 올립니다.

### 실습 2. 제목 수집 중 읽기 오류에서 복구하기

`collect_titles`가 읽은 첫 줄과 건너뛴 파일 이름을 각각 수집하도록 작성하세요. 빈 파일의 제목은 빈 문자열로 정합니다.

??? success "해설"
    문서마다 읽기 호출을 `try`에 넣고 `DocumentReadError`일 때 이름만 기록합니다. `else`에서 읽은 텍스트의 제목을 반환할 목록에 추가합니다.

### 실습 3. 출력 실패 전달하기

`show_titles`에서 각 제목을 `emit`으로 전달하고 읽기 실패 여부를 0 또는 1로 반환하세요. `emit`이 `OSError`를 올리는 경우도 시험하세요.

??? success "해설"
    수집이 끝난 뒤 제목을 출력합니다. `emit` 실패는 호출자에게 전파하고, 출력이 성공하면 건너뛴 목록이 비어 있는지에 따라 상태를 반환합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/exception-boundaries/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/exception-boundaries/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/exception-boundaries/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. raise NewError from error에서 원본 예외는 어디에서 확인하나요?"
    ??? success "정답과 해설"
        새 예외의 `__cause__`에서 원본을 확인합니다.

??? question "Q2. except 블록의 인자 없는 raise는 어떤 예외를 올리나요?"
    ??? success "정답과 해설"
        그 자리에서 처리 중인 예외를 다시 올립니다.

??? question "Q3. from None을 쓰면 원래 예외가 객체에서 삭제되나요?"
    ??? success "정답과 해설"
        이전 예외의 기본 표시를 억제합니다. 암시적 `__context__`에는 이전 예외가 남을 수 있습니다.

??? question "Q4. try가 성공하고 else의 출력에서 OSError가 나면 앞의 except가 받나요?"
    ??? success "정답과 해설"
        앞의 처리기는 try 본문의 예외만 받습니다. 예제의 출력 실패는 호출자 쪽으로 전달됩니다.

??? question "Q5. 첫 파일을 건너뛰고 두 번째 파일은 검사한 경우 상태는 얼마인가요?"
    ??? success "정답과 해설"
        예제의 정책에서는 두 번째 결과도 출력하고, 읽지 못한 파일이 있으므로 1을 반환합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. raise from으로 원인과 호출자용 예외를 연결한다.
    2. 인자 없는 raise는 처리 중인 예외를 다시 올린다.
    3. try에는 변환하거나 복구할 수 있는 작업을 둔다.
    4. 복구 이후에도 전체 성공 여부를 호출자에게 알린다.
    5. 출력 실패는 파일 읽기 실패와 다른 경계에서 처리한다.

!!! failure "가장 흔한 실수 3가지"
    - 원인 없이 새 예외를 올려 진단 정보가 흐려짐
    - 출력 실패까지 포괄해서 다음 문서로 진행
    - 건너뛴 파일이 있어도 전체 성공으로 반환

[12. 타입 힌트와 호출 계약](callable-contracts.md)에서는 검사 규칙을 넘길 때 호출자가 기대하는 인자와 반환 형태를 표현합니다.

## 더 읽기

- [언어 레퍼런스 · raise 문](https://docs.python.org/3.12/reference/simple_stmts.html#the-raise-statement)
- [언어 레퍼런스 · try 문](https://docs.python.org/3.12/reference/compound_stmts.html#the-try-statement)
- [튜토리얼 · 예외 연결](https://docs.python.org/3.12/tutorial/errors.html#exception-chaining)
- [내장 예외 · 예외 컨텍스트](https://docs.python.org/3.12/library/exceptions.html#exception-context)
