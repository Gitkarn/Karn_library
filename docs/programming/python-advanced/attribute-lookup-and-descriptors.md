# 01. 속성 탐색과 Descriptor

예상 소요 55분 · 선행 지식 중급 05·06·15강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    기본 인스턴스 조회에서는 MRO로 클래스 후보를 먼저 찾고, 그 후보의 descriptor 종류와 인스턴스 상태를 비교해 읽을 값을 결정합니다.

## 이번 강의의 목표

- 클래스 딕셔너리를 탐색하는 순서와 인스턴스 딕셔너리의 우선순위를 구분한다.
- property와 일반 메서드의 가리기 동작을 예측한다.
- 검증한 값을 인스턴스마다 저장하는 데이터 descriptor를 구현한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
class Rule:
    @property
    def max_width(self):
        return 80
rule = Rule()
vars(rule)["max_width"] = 10
print(rule.max_width)
```

출력은 80일까요, 10일까요? `rule.max_width = 10`을 실행하면 어떤 일이 일어날까요?

## 이론 1. 클래스 후보를 찾고 읽기 우선순위를 적용하기

기본 `object.__getattribute__`를 쓰는 `obj.name`을 생각해 봅시다. 파이썬은 `type(obj).__mro__`에 나온 클래스의 딕셔너리에서 `name`을 찾아 처음 만난 값만 클래스 후보로 삼습니다. 후보의 타입과 객체의 저장 공간을 다음 순서로 살핍니다.

1. 클래스 후보가 `__get__`과 `__set__` 또는 `__delete__`를 제공하면 그 후보의 `__get__`을 호출합니다.
2. 객체에 인스턴스 딕셔너리가 있고 거기에 `name`이 있으면 저장된 값을 읽습니다.
3. 남은 클래스 후보가 `__get__`을 제공하면 호출합니다. 제공하지 않으면 클래스에 저장된 값을 반환합니다.
4. 기본 조회에서 `AttributeError`가 나면 점 표기나 `getattr()`을 통한 접근은 정의된 `__getattr__`에 기회를 줍니다.

하위 클래스가 같은 이름의 일반 값을 정의하면 그 값이 상위 클래스의 `property`를 가립니다. `object.__getattribute__(obj, "name")`을 직접 호출하면 `__getattr__` 단계가 빠집니다.

!!! warning "흔한 오해"
    부모에 데이터 descriptor가 존재한다는 사실만으로 우선순위가 정해지지는 않습니다. MRO에서 어느 클래스의 값이 후보로 선택되는지 먼저 확인하세요.

## 이론 2. 데이터와 비데이터 descriptor

descriptor는 자신의 타입에 `__get__`, `__set__`, `__delete__` 중 하나 이상을 제공하고 클래스 속성에 놓여 접근을 제어하는 객체입니다. `__set__` 또는 `__delete__`가 있는 객체를 데이터 descriptor라 부르고, `__get__`만 있는 객체를 비데이터 descriptor라 부릅니다. 읽기에서 인스턴스 값보다 앞서려면 데이터 descriptor에 `__get__`도 필요합니다.

예측 코드의 `property` 타입에는 setter를 작성하지 않아도 `__set__`이 있습니다. 읽으면 80을 얻고 대입하면 `AttributeError`가 납니다. 일반 함수는 비데이터 descriptor입니다. `obj.method`는 함수의 `__get__`으로 `obj`를 기억하는 메서드를 얻습니다. `Class.method`는 일반 함수를 반환합니다.

!!! warning "흔한 오해"
    인스턴스 딕셔너리에 descriptor 객체를 직접 넣어도 그 객체의 `__get__`이 자동으로 호출되지는 않습니다. 이 프로토콜은 클래스 후보에 적용됩니다.

## 이론 3. 대입을 검증한 뒤 인스턴스에 저장하기

[중급 15강 CLI](../python-intermediate/document-check-cli.md)는 인자 경계에서 `--max-width`가 양수인지 확인합니다. 여러 객체에서 공통으로 쓸 옵션에 같은 검사를 적용하고 싶다면 클래스 속성에 재사용할 `Width()`를 놓을 수 있습니다. 클래스가 만들어질 때 `__set_name__(owner, name)`이 전달하는 공개 이름으로 내부 키 `_max_width`를 만들고, `__set__`에서 검증을 끝낸 다음 각 인스턴스의 내부 키에 씁니다.

실습은 `type(value) is int`로 정확히 `int`만 받습니다. `bool`도 `int`의 하위 타입이어서 `isinstance(value, int)`는 `True`를 허용합니다. `__get__`에는 클래스 접근에서 `instance=None`이 들어오므로 descriptor 자체를 반환합니다.

!!! warning "흔한 오해"
    `__set__` 안에서 다시 `instance.max_width = value`를 실행하면 같은 setter에 재진입합니다. 내부 키를 쓰고 새 값이 유효할 때만 이전 상태를 바꾸세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/attribute-lookup-and-descriptors/demo.py
```

```python
--8<-- "examples/python-advanced/attribute-lookup-and-descriptors/demo.py"
```

```text
--8<-- "examples/python-advanced/attribute-lookup-and-descriptors/demo.expected"
```

읽기 전용 속성은 같은 키를 `vars(config)`에 넣어도 80을 반환합니다. 예제는 대입을 거절한 뒤 기존 값이 유지되는지 확인합니다. `label`을 인스턴스 값으로 가렸다가 삭제하면 함수의 바인딩이 다시 적용됩니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/attribute-lookup-and-descriptors/practice_starter.py
```

```python
--8<-- "examples/python-advanced/attribute-lookup-and-descriptors/practice_starter.py"
```

### 실습 1. 클래스 접근과 인스턴스 접근 나누기

`Width`의 `__set_name__`과 `__get__`을 채우세요. `Rule.max_width`가 등록된 descriptor이고, 인스턴스에서는 내부 키에 저장된 너비를 읽는지 확인하세요.

??? success "해설"
    `__set_name__`에서 공개 이름 앞에 `_`를 붙입니다. `instance is None`이면 `self`를 반환하고, 객체가 있으면 `getattr(instance, self.storage)`로 인스턴스별 값을 읽습니다.

### 실습 2. 양의 정수만 받기

`__set__`을 구현해 두 규칙에 80과 40을 저장하세요. 첫 객체의 공개 키에 10을 직접 넣은 뒤에도 80인지 확인하세요.

??? success "해설"
    `type(value) is int`와 `value >= 1`을 확인한 뒤 내부 키에 대입합니다. 공개 키를 넣어도 읽기에서 데이터 descriptor가 그 키보다 앞섭니다.

### 실습 3. 거절 후 다시 대입하기

`0`, `-1`, `True`, `'60'`을 차례로 대입해 `ValueError`를 확인하세요. 첫 객체의 한도가 80인 상태에서 72로 바꾸고 두 번째 객체가 여전히 40인지 비교하세요.

??? success "해설"
    유효하지 않은 인자에서 내부 키를 건드리기 전에 오류를 냅니다. 예외를 처리하는 쪽에서 올바른 값으로 다시 대입할 수 있습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/attribute-lookup-and-descriptors/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/attribute-lookup-and-descriptors/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/attribute-lookup-and-descriptors/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. setter가 없는 property와 인스턴스 키가 겹치면 어느 값인가요?"
    ??? success "정답과 해설"
        `property`가 제공하는 `__get__`으로 읽습니다. `property` 자체가 쓰기 프로토콜을 제공하므로 인스턴스 키보다 앞섭니다.

??? question "Q2. 메서드 이름에 인스턴스 값을 넣었다가 삭제하면 무엇을 읽나요?"
    ??? success "정답과 해설"
        대입 뒤에는 인스턴스에 저장된 값을 읽습니다. 삭제 뒤에는 클래스 함수가 다시 인스턴스에 바인딩됩니다.

??? question "Q3. 일반 함수를 Base.label로 읽을 때 self가 정해지나요?"
    ??? success "정답과 해설"
        이 클래스 접근으로 얻는 것은 함수입니다. 호출할 때 `Base.label(obj)`처럼 첫 인자를 전달할 수 있습니다.

??? question "Q4. 하위 클래스의 일반 값과 상위 클래스의 property가 같은 이름이면 어느 쪽을 후보로 삼나요?"
    ??? success "정답과 해설"
        MRO에서 먼저 나오는 하위 클래스의 값을 고릅니다. 인스턴스에 값이 있으면 이 일반 클래스 값보다 먼저 읽습니다.

??? question "Q5. 직접 호출한 object.__getattribute__도 __getattr__를 실행하나요?"
    ??? success "정답과 해설"
        직접 호출에서 이름을 못 찾으면 `AttributeError`가 나옵니다. `obj.name` 또는 `getattr(obj, name)`을 사용하면 `__getattr__`가 있는 객체에서는 그 후속 처리가 이뤄집니다.

```bash
python3 examples/python-advanced/attribute-lookup-and-descriptors/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. MRO의 첫 클래스 값이 우선순위 판단의 후보가 된다.
    2. 읽을 수 있는 데이터 descriptor가 인스턴스 딕셔너리보다 앞선다.
    3. 비데이터 descriptor는 같은 이름의 인스턴스 변수로 가릴 수 있다.
    4. 클래스 접근과 인스턴스 접근은 `__get__`에 다른 인자를 넘긴다.
    5. 검증된 값은 descriptor 자체 대신 각 인스턴스에 보관한다.

!!! failure "가장 흔한 실수 3가지"
    - setter가 없는 `property`를 비데이터 descriptor로 분류
    - 인스턴스 속성에 넣은 객체의 descriptor 동작을 기대
    - 검증 결과를 descriptor의 공유 상태에 저장

다음 강의는 클래스 후보를 찾는 순서를 다루는 [02. MRO와 협력적 상속](mro-and-cooperative-inheritance.md)입니다.

## 더 읽기

- [Descriptor 가이드 · 인스턴스를 통한 접근](https://docs.python.org/3.12/howto/descriptor.html#invocation-from-an-instance)
- [Descriptor 가이드 · 이름 통지](https://docs.python.org/3.12/howto/descriptor.html#automatic-name-notification)
- [언어 레퍼런스 · 속성 접근 제어](https://docs.python.org/3.12/reference/datamodel.html#customizing-attribute-access)
