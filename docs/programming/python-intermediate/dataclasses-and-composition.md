# 07. 데이터 클래스와 구성

예상 소요 50분 · 선행 지식 중급 02·05~06강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    필드의 기본값과 변경 범위를 정하고, 규칙 객체를 조합해 문서를 검사합니다.

## 이번 강의의 목표

- 데이터 클래스가 필드로부터 만들어 주는 메서드를 설명한다.
- default_factory를 사용해 문서마다 독립적인 보고서 상태를 준비한다.
- 검사 규칙을 객체로 받아 결과에 모으고 잘못된 설정을 초기에 진단한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
from dataclasses import dataclass, field
@dataclass
class Report:
    findings: list[str] = field(default_factory=list)
given = []
a, b = Report(given), Report()
given.append("heading")
print(a.findings, b.findings)
```

명시적으로 전달한 목록과 생략해서 만든 목록에는 각각 어떤 값이 보일까요?

## 이론 1. 필드와 생성되는 메서드

`@dataclass`는 선언된 필드로부터 기본적으로 `__init__`, `__repr__`, `__eq__`를 생성합니다. `Finding`의 줄 번호와 코드를 생성자에 넘기면 디버깅용 표현에도 두 값이 나오고, 생성된 동등성 비교는 같은 타입의 인스턴스끼리 비교에 포함된 필드를 사용합니다. 필드 선언에 적은 타입 힌트만으로 값의 타입이 실행 시 검사되지는 않습니다.

`LineLength`에서는 자동 생성된 `__init__`이 필드를 설정한 뒤 `__post_init__`을 호출합니다. 여기서 양의 한도 조건을 검사하면 잘못된 설정을 문서 순회 전 발견할 수 있습니다. 예제는 정수 인자를 전제로 하므로 CLI에서 문자열 옵션을 받을 때는 숫자로 바꾸는 단계도 필요합니다.

!!! warning "흔한 오해"
    `limit: int`만 써 두면 `0`이나 음수도 전달할 수 있습니다. 허용하는 값의 범위는 초기화 경계에서 직접 검사합니다.

## 이론 2. 가변 기본값과 변경 범위

`field(default_factory=list)`의 `list`는 인자 없이 호출할 수 있는 팩토리입니다. 생성된 초기화 메서드가 `findings` 인자를 생략한 호출을 받으면 팩토리를 실행합니다. 예측 예에서 `a.findings`는 전달한 `given`을 그대로 참조하고, `b.findings`는 새 목록입니다. 따라서 `['heading'] []`가 출력됩니다. 호출자가 전달한 목록도 독립적으로 보관하려면 명시적으로 복사하는 정책을 정하세요.

`findings: list[str] = []`로 선언하면 Python 3.12 이상에서 `@dataclass` 적용 시 `ValueError`가 발생합니다. 데이터 클래스는 이 경우처럼 해시할 수 없는 기본값을 가변성의 근사 기준으로 거부합니다. 새 목록에 대한 요구는 `default_factory=list`에 직접 담습니다.

`frozen=True`는 일반적인 필드 대입을 막습니다. 내부에 목록을 넣으면 그 목록의 내용은 바꿀 수 있고, 기본 비교·해시 생성 규칙을 쓰는 클래스에서는 그 목록 때문에 `hash(instance)`가 실패할 수도 있습니다. 예제의 `Finding`은 정수와 문자열을 보관하고, 지적 사항을 계속 모아야 하는 `Report`는 가변 목록을 보관합니다.

!!! warning "흔한 오해"
    `default_factory=list()`는 이미 생성한 목록을 전달합니다. 목록을 만드는 호출 가능 객체 `list`를 괄호 없이 넘기세요.

## 이론 3. 규칙 객체를 조합하는 구성

`Inspector`는 `LineLength`를 필드로 받아 `rule.check(line)`을 호출합니다. 검사기는 검사 절차를, 규칙은 한 줄의 판정 기준을 담당합니다. 이렇게 객체를 필드로 갖고 그 동작을 이용하는 방법을 구성이라고 합니다. 한도를 바꾸려면 서로 다른 `LineLength` 객체를 주입할 수 있습니다. 검사 메서드는 호출할 때마다 새 `Report`를 만들어 결과를 독립적으로 보관합니다.

CLI에서는 줄 길이 옵션을 확인해 규칙 객체를 먼저 만들고, 문서별로 검사 결과를 보고서에 모을 수 있습니다. 이 예의 `len(text)`는 문자열 원소 수를 세므로 터미널 표시 폭과는 다를 수 있습니다. 테스트에서는 짧은 줄, 한도와 같은 길이의 줄, 긴 줄을 직접 넘길 수 있습니다.

!!! warning "흔한 오해"
    하나의 보고서를 검사기 필드에 계속 보관하면 여러 문서의 결과가 섞이기 쉽습니다. 이 예의 검사기는 규칙을 보관하고 문서마다 보고서를 새로 반환합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/dataclasses-and-composition/demo.py
```

```python
--8<-- "examples/python-intermediate/dataclasses-and-composition/demo.py"
```

```text
--8<-- "examples/python-intermediate/dataclasses-and-composition/demo.expected"
```

한도가 `0`이면 초기화 중 `ValueError`가 납니다. 양의 한도 `5`로 규칙을 다시 만들면 첫 문서의 두 번째 줄만 규칙을 위반합니다. 두 번째 보고서가 별도 목록을 가진다는 사실도 확인합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/dataclasses-and-composition/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/dataclasses-and-composition/practice_starter.py"
```

### 실습 1. 보고서 목록 분리

`findings` 필드를 추가하고 보고서 두 개에서 한 쪽만 수정하세요.

??? success "해설"
    `field(default_factory=list)`로 초기값을 생략한 각 보고서에 목록을 하나씩 만듭니다.

### 실습 2. 한도 검증

`LineLength`를 0 또는 음수로 초기화하는 경우를 거부하세요.

??? success "해설"
    `__post_init__`에서 `self.limit < 1`을 검증합니다. 답안은 음수의 `ValueError`와 유효한 설정의 결과를 시험합니다.

### 실습 3. 규칙 조합

같은 입력을 한도 3과 4의 규칙으로 각각 검사하고 줄 번호를 확인하세요.

??? success "해설"
    `enumerate(lines, start=1)`의 번호와 규칙 코드를 `Finding`으로 저장합니다. 길이 4인 두 번째 줄은 한도 3인 경우에만 보고됩니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/dataclasses-and-composition/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/dataclasses-and-composition/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/dataclasses-and-composition/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 생성된 __eq__는 필드가 같은 하위 클래스 인스턴스와도 같다고 판단하나요?"
    ??? success "정답과 해설"
        이 기본 비교는 동일한 타입의 인스턴스끼리 필드를 비교합니다. `Report`와 `Preview`는 같은 경로라도 서로 다른 타입입니다.

??? question "Q2. findings를 생략한 생성자 호출 두 번은 목록을 공유하나요?"
    ??? success "정답과 해설"
        각 초기화가 `list()`를 호출하므로 두 목록이 독립적입니다.

??? question "Q3. 생성자에 넘긴 목록을 나중에 수정하면 보고서에 어떤 값이 보이나요?"
    ??? success "정답과 해설"
        이 코드는 넘겨받은 목록을 그대로 필드에 저장합니다. 목록에서 추가한 항목이 보고서에서도 보입니다.

??? question "Q4. frozen=True인 데이터 클래스에서 목록 원소를 추가할 수 있나요?"
    ??? success "정답과 해설"
        필드 자체에 대입하면 `FrozenInstanceError`가 나지만, 목록의 `append`는 가능합니다. 해시에 포함되는 목록 때문에 `hash`는 실패할 수 있습니다.

??? question "Q5. 같은 검사기 코드에서 길이 4인 문자열의 판정이 달라질 수 있나요?"
    ??? success "정답과 해설"
        검사기가 보관하는 규칙이 한도 3이면 위반이고 한도 4이면 통과입니다. 주입한 규칙의 설정이 판정을 결정합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 데이터 클래스는 필드로 초기화와 표시, 동등성의 기본 동작을 만든다.
    2. 검증이 필요하면 생성된 초기화 뒤 `__post_init__`에서 확인할 수 있다.
    3. 생략된 가변 기본값에는 `default_factory`로 새 객체를 만든다.
    4. `frozen=True`의 필드 대입 제한은 내부 객체에 전파되지 않는다.
    5. 규칙을 필드로 받은 검사기가 문서별 보고서를 만든다.

!!! failure "가장 흔한 실수 3가지"
    - 목록 리터럴을 필드 기본값으로 선언
    - 타입 힌트만으로 입력이 검증된다고 가정
    - 여러 문서의 결과를 같은 가변 보고서에 기록

다음 강의는 [08. Iterable·Iterator·Generator](iterables-and-generators.md)입니다.

## 더 읽기

- [표준 라이브러리 · 데이터 클래스](https://docs.python.org/3.12/library/dataclasses.html#dataclasses.dataclass)
- [표준 라이브러리 · field와 기본 팩토리](https://docs.python.org/3.12/library/dataclasses.html#dataclasses.field)
- [표준 라이브러리 · 초기화 후 처리](https://docs.python.org/3.12/library/dataclasses.html#post-init-processing)
- [표준 라이브러리 · 가변 기본값](https://docs.python.org/3.12/library/dataclasses.html#mutable-default-values)
