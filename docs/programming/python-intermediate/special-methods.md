# 06. 데이터 모델과 특수 메서드

예상 소요 50분 · 선행 지식 중급 01·05강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    객체의 표시와 값 비교를 정의하고, 같은 값의 키가 같은 해시를 유지하도록 설계합니다.

## 이번 강의의 목표

- 내장 연산과 특수 메서드의 연결을 설명하고 repr과 str을 나눈다.
- 동등성을 구성하는 필드를 정하고 지원하지 않는 타입에 NotImplemented를 반환한다.
- 해시 가능한 값과 수정 가능한 기록을 나눠 집계한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
class Finding:
    def __eq__(self, other):
        return type(self) is type(other)

a = Finding()
b = Finding()
print(a is b, a == b)
print(hash(a))
```

첫 출력의 두 값은 무엇일까요? 두 번째 줄은 어떤 결과를 낼까요?

## 이론 1. 연산이 호출하는 특수 메서드

`repr(x)`, `str(x)`, `len(x)` 같은 연산은 해당 타입의 특수 메서드로 동작을 정합니다. 사용자 정의 객체에서 `len(x)`처럼 암묵적으로 특수 메서드를 찾는 경우에는 타입에서 찾습니다. 인스턴스의 `x.__len__`에 함수를 대입하면 직접 호출의 결과는 바꿀 수 있어도 `len(x)`의 동작을 바꾸려면 클래스에 정의해야 합니다.

`__repr__`은 디버깅에 필요한 타입과 값을 보여 주는 문자열을 반환합니다. 가능하면 객체를 다시 만드는 표현식과 비슷하게 쓰되, 항상 실행할 수 있어야 한다는 조건은 없습니다. `__str__`은 `str(x)`와 `print(x)`에 쓸 읽기 쉬운 문자열을 반환합니다. `__str__`을 따로 구현하지 않으면 기본 동작은 `__repr__`을 사용합니다. CLI의 한 줄 보고에는 `str`을, 개발 중 객체 점검에는 `repr`을 사용할 수 있습니다.

!!! warning "흔한 오해"
    객체의 출력 표현을 고쳤더라도 `==`의 기준을 바꾸려면 동등성을 따로 정의해야 합니다.

## 이론 2. 동일성과 값의 동등성

`is`는 같은 객체를 가리키는지 확인합니다. `==`에서는 비교할 두 타입의 `__eq__`가 관여합니다. 예측 예에서는 서로 다른 객체가 같은 타입이라 `False True`가 출력됩니다. 문서 검사에서는 경로, 줄 번호, 규칙 코드가 모두 일치할 때 같은 지적 사항으로 보는 식으로 기준을 정합니다.

이 예제의 `FindingKey.__eq__`는 타입이 다르면 `NotImplemented`를 반환합니다. 이 값은 해당 피연산자 조합을 직접 처리할 수 없다는 뜻입니다. 파이썬은 상대 쪽 비교도 시도할 수 있고, 오른쪽 타입이 왼쪽의 엄격한 하위 타입이면 오른쪽에 우선권이 있습니다. 두 쪽 모두 처리를 맡지 않으면 `==`는 동일성으로 돌아갑니다. 문자열과 비교하는 이 예제에서는 결과가 `False`입니다.

!!! warning "흔한 오해"
    `NotImplemented`는 비교 메서드에서 반환하는 값입니다. 예외인 `NotImplementedError`를 던지면 비교 절차가 중단됩니다.

## 이론 3. 해시 계약과 변경 가능한 값

동등한 해시 가능 객체는 같은 해시를 가져야 합니다. 같은 해시를 가진 두 값은 충돌할 수도 있으므로 동등하다고 결론 내릴 수 없습니다. 해시는 객체의 수명 동안 바뀌지 않아야 하며, 키를 등록한 뒤에는 동등성에 쓰는 값도 안정적으로 유지해야 합니다. 예제는 비교에 사용하는 문자열과 정수의 튜플을 해시합니다. `_parts`는 내부용이라는 관례이므로 이 클래스에서는 키의 구성값을 바꾸지 않는 사용 계약이 필요합니다. 내장 문자열을 포함한 해시의 정수값은 프로세스 사이에 달라질 수 있어 출력이나 파일 형식으로 고정하지 않습니다.

`__eq__`를 정의하면서 `__hash__`를 제공하지 않으면 파이썬은 일반적으로 클래스의 `__hash__`를 `None`으로 설정합니다. 예측 예의 `hash(a)`는 그래서 `TypeError`입니다. 설명문을 수정할 수 있는 `DraftFinding`은 직접 키로 쓰지 않고, 집계에는 별도의 `FindingKey`를 씁니다. 다음 강의에서는 필드 재대입을 제한하는 데이터 클래스를 사용합니다.

!!! warning "흔한 오해"
    가변 값에 상위 클래스의 해시를 되살리면 동등성과 해시가 어긋날 수 있습니다. 수정 가능한 기록에서 집계가 필요하면 비교 기준만 불변 키로 만들어 사용하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/special-methods/demo.py
```

```python
--8<-- "examples/python-intermediate/special-methods/demo.py"
```

```text
--8<-- "examples/python-intermediate/special-methods/demo.expected"
```

같은 경로·줄·코드로 만든 두 키는 서로 다른 객체이며, 값과 해시는 같습니다. `DraftFinding`을 딕셔너리 키로 넣다가 `TypeError`가 나면 그 객체에서 집계용 키를 꺼내 다시 집계합니다. 해시의 실제 숫자 대신 동등성과 집계 결과를 확인합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/special-methods/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/special-methods/practice_starter.py"
```

### 실습 1. 디버깅 표현 만들기

`repr(Finding('guide.md', 3, 'heading'))`가 타입 이름과 세 값을 표시하도록 구현하세요.

??? success "해설"
    f-string에서 문자열 필드에 `!r`을 쓰면 따옴표와 이스케이프까지 디버깅에 필요한 형태로 표시할 수 있습니다.

### 실습 2. 동등 조건 검증

경로·줄 번호·코드가 같은 두 객체와 줄 번호만 다른 객체를 비교하세요. 다른 타입도 직접 `__eq__`에 전달해 보세요.

??? success "해설"
    같은 타입에서만 세 필드를 비교합니다. 지원하지 않는 피연산자는 `NotImplemented`를 반환합니다.

### 실습 3. 튜플 키로 집계

지적 사항의 세 값을 튜플로 만들어 중복 발생 횟수를 세세요. 동일한 건 두 개와 줄 번호가 다른 한 건을 넣어 보세요.

??? success "해설"
    `(path, line, code)`의 각 원소는 해시 가능합니다. 집계 시점에 만든 튜플을 키로 쓰면 같은 건은 2회, 다른 줄의 건은 1회가 됩니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/special-methods/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/special-methods/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/special-methods/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 인스턴스에 __len__을 대입하면 len(value)도 바뀌나요?"
    ??? success "정답과 해설"
        직접 `value.__len__()`로 읽는 값은 바뀝니다. `len(value)`는 타입에서 특수 메서드를 찾아 이 예에서는 클래스의 구현을 호출합니다.

??? question "Q2. 다른 타입을 지원하지 않는 __eq__가 돌려줄 값은 무엇인가요?"
    ??? success "정답과 해설"
        `NotImplemented`입니다. 예제에서는 문자열도 해당 키와의 비교를 처리하지 않으므로 `==`가 동일성 비교로 돌아가 `False`가 됩니다.

??? question "Q3. 서로 다른 두 키가 값으로 같으면 딕셔너리에서 같은 항목을 찾을 수 있나요?"
    ??? success "정답과 해설"
        비교에 사용하는 값이 같고 해시 계약도 지키므로 첫 키로 저장한 항목을 두 번째 키로 찾을 수 있습니다.

??? question "Q4. 두 키의 해시가 같으면 반드시 같은 값인가요?"
    ??? success "정답과 해설"
        충돌할 수 있습니다. 예를 들어 둘 다 `0`을 반환하더라도 코드 값이 다르면 비교 결과는 거짓이고 집합에 둘 다 들어갑니다.

??? question "Q5. __eq__를 정의하고 __hash__를 제공하지 않은 인스턴스에 hash를 호출하면?"
    ??? success "정답과 해설"
        이 경우 `__hash__`가 `None`으로 설정되어 `TypeError`가 발생합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 암묵적 특수 메서드 호출은 타입에서 구현을 찾는다.
    2. `repr`과 `str`은 각자 필요한 표현을 반환한다.
    3. 다른 타입의 지원하지 않는 비교는 `NotImplemented`로 알린다.
    4. 동등한 해시 가능 객체는 같은 해시를 갖는다.
    5. 수정 가능한 기록의 집계에는 불변 값으로 만든 키를 사용한다.

!!! failure "가장 흔한 실수 3가지"
    - `NotImplemented`를 반환하는 대신 `NotImplementedError`를 발생시킴
    - 해시 충돌만으로 동등성을 판단
    - 키에 넣은 객체의 비교 기준을 변경

다음 강의는 [07. 데이터 클래스와 구성](dataclasses-and-composition.md)입니다.

## 더 읽기

- [언어 레퍼런스 · 기본 사용자 정의](https://docs.python.org/3.12/reference/datamodel.html#basic-customization)
- [언어 레퍼런스 · 특수 메서드 조회](https://docs.python.org/3.12/reference/datamodel.html#special-method-lookup)
- [용어집 · hashable](https://docs.python.org/3.12/glossary.html#term-hashable)
