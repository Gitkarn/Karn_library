# 12. 타입 힌트와 호출 계약

예상 소요 50분 · 선행 지식 중급 02·07·11강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    검사기가 규칙을 호출하는 형태를 타입으로 표현하고 런타임에 따로 검증할 경계를 정합니다.

## 이번 강의의 목표

- Callable로 위치 인자를 받는 판정기를 표현한다.
- Protocol과 __call__로 키워드 전용 인자를 포함한 구조적 계약을 정의한다.
- runtime_checkable 검사와 실제 호출·반환값 검증을 구분한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def rule(line: str, /, *, number: int) -> str:
    return str(number)

print(rule("line", number=3))
print(rule("line", number="three"))
```

두 번째 출력에서 파이썬이 `number: int`를 강제할까요?

## 이론 1. 간단한 판정기는 Callable로 받기

`Callable[[str], bool]`은 문자열 한 개를 위치 인자로 받아 불리언을 돌려주는 호출 계약입니다. `matching_lines`가 이 계약으로 판정기를 받으므로 함수를 정의하거나 람다를 넘길 수 있고, 조건에 맞는 줄 번호만 얻습니다. `collections.abc`에서 `Callable`과 `Iterable`을 가져옵니다.

예측 예제는 `3`과 `three`를 출력합니다. 일반 함수 호출에서 파이썬은 실제 인자 바인딩 규칙을 적용하지만 주석의 `int`에 따라 값의 타입을 자동 확인하거나 변환하지 않습니다. 타입 검사 도구는 주석을 읽어 예측 코드의 두 번째 호출을 진단할 수 있습니다.

!!! warning "흔한 오해"
    Callable의 대괄호 목록에는 이 예에서 필요한 위치 인자 타입을 씁니다. 키워드 전용 인자의 이름을 그 목록에 표현할 수 없습니다.

## 이론 2. 키워드가 있는 호출은 Protocol로 표현하기

문서 검사기는 `rule(line, number=number)`로 호출하고 지적 내용을 `str`로, 지적할 부분이 없으면 `None`으로 받습니다. `Rule(Protocol)`에 `__call__(self, line: str, /, *, number: int) -> str | None`을 적으면 호출 측의 위치 전용 인자와 키워드 전용 인자를 함께 표현합니다. `/` 앞의 `line`은 위치 인자로, `*` 뒤의 `number`는 이름으로 전달합니다.

구조적 타이핑에서는 구현이 `Rule`을 명시적으로 상속하지 않아도 계약의 호출을 받을 수 있으면 타입 검사에서 호환됩니다. 함수와 `BlankLine` 인스턴스 모두 이 형태를 구현할 수 있습니다. 규칙에 설정이 필요하면 `MaxWidth`처럼 인스턴스에 값을 저장합니다.

!!! warning "흔한 오해"
    `number=` 호출을 받는 계약에 `index=`만 받을 수 있는 함수를 넘기면 인자 바인딩에서 실패합니다.

## 이론 3. 런타임 검사가 확인하는 범위

`@runtime_checkable`은 해당 프로토콜을 `isinstance` 검사에 사용할 수 있게 합니다. 필요한 속성의 존재를 살피는 검사이므로 메서드의 인자나 반환 타입까지 비교하지 않습니다. 예제의 `wrong_keyword`는 `__call__` 속성이 있어 이 검사를 통과하지만, 검사기의 실제 호출에서는 `number`를 받지 못합니다. `callable(obj)`도 주어진 호출의 성공을 보장하지 않습니다.

외부에서 전달된 규칙의 결과는 검사 경계에서 필요에 따라 확인합니다. 예제는 `None`을 통과시키고, 지적 사항은 문자열인지 검사한 다음 수집합니다. `message is not None` 조건은 계약에서 허용하는 빈 문자열도 유지합니다. 반환 타입이 잘못되었거나 호출에서 `TypeError`가 나면 규칙 쪽을 진단할 수 있게 전파합니다.

!!! warning "흔한 오해"
    규칙 내부에서도 TypeError가 발생할 수 있습니다. 모든 TypeError를 인자 형식 문제로 해석해 무시하면 실제 구현 오류를 숨기게 됩니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/callable-contracts/demo.py
```

```python
--8<-- "examples/python-intermediate/callable-contracts/demo.py"
```

```text
--8<-- "examples/python-intermediate/callable-contracts/demo.expected"
```

단순 판정기와 호출 가능한 규칙 객체가 같은 줄 목록을 검사합니다. 이어 타입 검사에서 거절될 규칙을 일부러 전달합니다. 런타임의 `isinstance`는 참이지만 실제 호출은 실패합니다. 데모가 그 실패를 받은 뒤 올바른 규칙으로 다시 실행하며, 자동 검사는 반환 타입이 어긋나는 구현도 확인합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/callable-contracts/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/callable-contracts/practice_starter.py"
```

### 실습 1. 판정기의 타입 붙이기

`select`의 `predicate`에 주석을 붙이고 참을 반환한 줄 번호만 구하세요. 빈 문자열과 일반 제목으로 확인하세요.

??? success "해설"
    `Callable[[str], bool]`로 받고 `matching_lines(lines, predicate)`를 호출합니다. `bool`을 넘기면 빈 문자열이 제외됩니다.

### 실습 2. 설정을 가진 규칙 작성하기

`MaxWidth`에서 저장한 한도를 초과한 줄에만 지적 사항을 반환하세요. 한도와 같은 길이도 확인하세요.

??? success "해설"
    `__call__`에 위치 전용 `line`과 키워드 전용 `number`를 두고 `len(line) > self.limit`일 때만 메시지를 반환합니다.

### 실습 3. 외부 규칙의 반환값 검사하기

`apply_rule`에서 규칙의 메시지를 모으세요. 정수를 돌려주는 규칙이 `isinstance(rule, Rule)`를 통과해도 거절되는지 시험하세요.

??? success "해설"
    `findings`에 위임하면 `None`은 건너뛰고 문자열만 수집합니다. 정수처럼 계약에 맞지 않는 결과는 `TypeError`를 전파합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/callable-contracts/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/callable-contracts/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/callable-contracts/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. Callable[[str], bool]에서 호출자가 기대하는 것은 무엇인가요?"
    ??? success "정답과 해설"
        문자열 한 개를 위치 인자로 전달하고 불리언 결과를 받는 계약입니다.

??? question "Q2. Rule의 구현 클래스가 Rule을 상속해야 하나요?"
    ??? success "정답과 해설"
        구조적 타입 검사에서는 상속 없이도 필요한 호출 형태를 지원하는 구현을 사용할 수 있습니다.

??? question "Q3. number 대신 index만 키워드로 받을 수 있는 함수가 호환되나요?"
    ??? success "정답과 해설"
        검사기는 `number=`로 호출하므로 그 호출을 지원하지 않습니다.

??? question "Q4. isinstance(rule, Rule)가 참이면 반환값의 타입도 검증되었나요?"
    ??? success "정답과 해설"
        런타임 프로토콜 검사는 속성의 존재를 살핍니다. 타입과 서명은 이 검사에서 확인되지 않습니다.

??? question "Q5. 룰에서 None과 빈 문자열을 반환하면 각각 어떻게 처리되나요?"
    ??? success "정답과 해설"
        `None`은 건너뛰고 빈 문자열은 문자열 결과로 유지합니다. 별도의 내용 제약이 필요하면 호출 경계에서 정책을 추가합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. Callable은 간단한 위치 인자 호출의 계약을 표현한다.
    2. 콜백 Protocol은 키워드 인자를 포함한 서명을 명시할 수 있다.
    3. 호출 가능 객체는 상속 없이 구조적 계약을 만족할 수 있다.
    4. 타입 주석과 runtime_checkable 검사에는 서로 다른 역할과 범위가 있다.
    5. 외부 규칙의 실제 결과는 필요한 지점에서 검증한다.

!!! failure "가장 흔한 실수 3가지"
    - 키워드 전용 인자 이름을 계약에서 빠뜨림
    - isinstance 결과만 보고 호출 서명이나 반환값을 신뢰
    - None을 구분해야 하는 자리에 참·거짓 검사만 사용

현재 공개 강의를 마쳤습니다. [중급 학습 경로의 13. 모듈 경계와 명령줄 인터페이스](index.md#학습-경로)부터는 집필 예정입니다. 15강 문서 검사 CLI에서는 문서 읽기, 규칙 호출, 결과 보고를 하나의 진입점에 연결합니다.

## 더 읽기

- [typing · 호출 가능한 객체의 주석](https://docs.python.org/3.12/library/typing.html#annotating-callable-objects)
- [typing · Protocol](https://docs.python.org/3.12/library/typing.html#typing.Protocol)
- [typing · runtime_checkable](https://docs.python.org/3.12/library/typing.html#typing.runtime_checkable)
- [내장 함수 · callable](https://docs.python.org/3.12/library/functions.html#callable)
