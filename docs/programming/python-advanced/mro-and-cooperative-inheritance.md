# 02. MRO와 협력적 상속

예상 소요 50분 · 선행 지식 중급 05·15강, 심화 01강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    `super()`로 넘기는 다음 구현은 실제 객체 타입의 MRO에서 정해지며, 체인에 참여하는 모든 클래스가 같은 호출 계약을 지킵니다.

## 이번 강의의 목표

- 다이아몬드 구조에서 클래스 탐색 순서를 `__mro__`로 확인한다.
- `super()`가 실제 타입과 현재 클래스에 따라 어떤 구현을 찾는지 설명한다.
- 키워드를 단계별로 소비하는 생성자 계약과 오류를 검증한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
class Scan: pass
class Normalize(Scan): pass
class Label(Scan): pass
class Report(Normalize, Label): pass
print([cls.__name__ for cls in Report.__mro__])
```

Normalize와 Label 사이에 공통 기반 클래스 Scan이 들어갈까요? Scan은 몇 번 보일까요?

## 이론 1. C3가 합치는 탐색 순서

[01강](attribute-lookup-and-descriptors.md)의 클래스 후보는 MRO(Method Resolution Order, 메서드 탐색 순서)에 따라 선택합니다. `Report(Normalize, Label)`의 기본 MRO는 클래스 정의에서 직접 기반을 적은 순서인 Normalize → Label을 따릅니다. Normalize와 Label 각각의 탐색 순서에서도 Scan이 그 클래스 뒤에 있으므로 결과는 Report → Normalize → Label → Scan → object입니다.

기본 메타클래스 `type`은 C3 선형화를 사용합니다. 각 기반 클래스의 MRO와 직접 기반 클래스 목록을 합칠 때, 목록의 맨 앞 후보가 다른 목록의 뒷부분에 등장하면 뒤로 미룹니다. 이 규칙으로 직접 기반의 선언 순서와 상위 클래스에서 확정한 상대 순서를 보존합니다. 양립할 후보가 없으면 클래스 정의에서 `TypeError`가 발생합니다. 예를 들어 `Both(Left, Right)`와 `Reverse(Right, Left)`를 동시에 기반으로 삼으면 두 순서를 모두 지킬 수 없습니다.

!!! warning "흔한 오해"
    다중 상속 그래프를 왼쪽 끝까지 먼저 내려가는 순서로 읽으면 공통 조상에 너무 일찍 도달합니다. `Class.__mro__`로 실제 검색 순서를 확인하세요.

## 이론 2. 현재 클래스 이후를 가리키는 super

보통의 인스턴스 메서드에 쓴 `super()`는 `super(정의한_클래스, self)` 형태의 프록시를 만듭니다. `super().stages`는 `type(self)`의 MRO에서 정의한 클래스 뒤부터 그 이름을 찾습니다. `Normalize().stages()`의 경우 다음 구현은 `Scan.stages`입니다. 같은 Normalize 메서드라도 `Report()`에 바인딩되면 다음 구현은 `Label.stages`입니다.

협력 메서드에서는 각 구현이 자기 일을 하고 호환되는 인자로 `super().stages()`에 한 번 넘깁니다. `Scan`은 여기서 목록을 만드는 종착점입니다. 이 계약을 지키면 양쪽 단계를 지나 Scan까지 한 번 방문합니다. Normalize에서 `Scan.stages(self)`를 직접 부르면 Label이 MRO에 남아 있어도 그 단계는 호출되지 않습니다. `super()` 프록시는 상속된 속성을 찾아주는 장치이며 실제 호출은 뒤따르는 괄호에서 일어납니다.

!!! warning "흔한 오해"
    MRO에 이름이 있다는 사실만으로 메서드 호출이 보장되지는 않습니다. 중간 구현이 반환하기 전에 다음 구현에 넘기는지 확인하세요.

## 이론 3. 생성자 인자도 체인의 계약으로 다루기

[중급 15강](../python-intermediate/document-check-cli.md)의 인자 파싱 뒤 옵션 객체를 구성한다고 가정합니다. 여러 클래스가 너비와 입력 출처를 맡는 실습에서는 키워드 전용 인자를 씁니다. `Width`는 `max_width`를, `Source`는 `source`를 소비하고 각각 `super().__init__(**remaining)`으로 다른 키워드를 전달합니다. 공통 기반 `Options`는 남은 이름을 거절하고 인자 없이 `object.__init__`으로 넘깁니다.

각 구성 요소의 인자 이름을 다르게 두면 기반을 뒤집어도 이 실습에서 두 값을 모두 받을 수 있습니다. 하지만 두 단계의 실행 순서가 의미를 갖는 메서드라면 양쪽 순서가 같은 결과를 낸다고 가정할 수 없습니다. 독립적인 검사 함수를 순서대로 실행하는 정도라면 중급 CLI처럼 함수의 순서를 명시하는 설계도 유지할 수 있습니다. 여러 클래스가 함께 확장해야 할 계약이 있을 때 그 인자와 종착점을 명시하세요.

!!! warning "흔한 오해"
    어느 생성자가 `**remaining`을 받아 조용히 버리면 정상 입력처럼 보일 수 있습니다. 종착점에서 남은 키워드를 확인해 오타를 드러내세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/mro-and-cooperative-inheritance/demo.py
```

```python
--8<-- "examples/python-advanced/mro-and-cooperative-inheritance/demo.py"
```

```text
--8<-- "examples/python-advanced/mro-and-cooperative-inheritance/demo.expected"
```

두 보고서에서 `Scan`은 MRO에 한 번 나옵니다. 하나는 Normalize 단계가 `Scan`을 직접 불러 Label을 건너뜁니다. 협력하는 보고서는 Label도 지나 세 단계가 모두 기록됩니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/mro-and-cooperative-inheritance/practice_starter.py
```

```python
--8<-- "examples/python-advanced/mro-and-cooperative-inheritance/practice_starter.py"
```

### 실습 1. 남은 옵션을 검사하는 종착점

`Options`에 남은 키가 있으면 `TypeError`를 내고, 비어 있으면 인자 없이 다음 생성자로 넘기세요.

??? success "해설"
    `remaining`에 키가 남았다면 정렬한 이름으로 진단을 만듭니다. 정상 입력에서 `object.__init__`에는 여분 인자가 전달되지 않습니다.

### 실습 2. 각 단계에서 자기 옵션만 받기

Width와 Source가 각자의 키워드를 저장하고 남은 인자를 넘기게 하세요. 두 기반을 뒤집은 조합도 만들어 같은 설정 값이 나오는지 확인하세요.

??? success "해설"
    키워드 전용 매개변수에 바인딩된 이름은 `remaining`에 없으므로 각 단계가 나머지만 전달합니다. 이 실습에서 두 값은 서로 독립입니다.

### 실습 3. 오타를 확인하고 정상 입력으로 재시도

유효한 `source`에 더해 오타 `sourc`를 전달하세요. 어느 단계에서 거절되는지 확인한 뒤 오타를 빼고 두 조합을 다시 생성하세요.

??? success "해설"
    필수 인자는 이미 소비되므로 오타는 `Options`까지 도달합니다. 예제는 직접 정의한 오류 문구를 확인하고 다음 생성에서 두 값이 채워지는지 비교합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/mro-and-cooperative-inheritance/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/mro-and-cooperative-inheritance/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/mro-and-cooperative-inheritance/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 다이아몬드에서 공통 기반 Stop은 MRO에 몇 번 나오나요?"
    ??? success "정답과 해설"
        한 번입니다. 속성 후보도 이 순서에서 가장 먼저 해당 이름을 정의한 클래스를 기준으로 선택합니다.

??? question "Q2. Both 객체의 Left 메서드에서 super().visit()은 어느 구현을 찾나요?"
    ??? success "정답과 해설"
        `Both(Left, Right)`의 MRO에서 Left 뒤의 Right에 `visit`이 있으므로 Right에서 시작합니다.

??? question "Q3. 기반 클래스 순서를 뒤집으면 left와 right의 출력 순서는 어떻게 바뀌나요?"
    ??? success "정답과 해설"
        `Reverse(Right, Left)`는 right를 left보다 먼저 방문하며 stop은 마지막에 한 번 호출합니다.

??? question "Q4. Both(Left, Right)와 Reverse(Right, Left)를 함께 상속할 수 있나요?"
    ??? success "정답과 해설"
        기본 C3에서는 Left와 Right의 상대 순서 요구가 서로 충돌해 클래스 정의에서 `TypeError`가 납니다.

??? question "Q5. Skip 단계에서 결과를 즉시 반환하면 Right도 실행되나요?"
    ??? success "정답과 해설"
        Right는 MRO에 있어도 호출되지 않습니다. 협력 메서드가 명시적으로 다음 구현에 위임할 때 호출 체인이 이어집니다.

```bash
python3 examples/python-advanced/mro-and-cooperative-inheritance/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `__mro__`로 실제 클래스 탐색 순서를 확인한다.
    2. 기본 C3는 기반 순서와 상위 타입이 정한 상대 순서를 보존한다.
    3. `super()`는 실제 객체의 MRO에서 현재 클래스 이후를 탐색한다.
    4. 협력 체인은 호환되는 인자와 종착점을 정한다.
    5. 처리하지 않은 키워드의 검사는 종착점에 둔다.

!!! failure "가장 흔한 실수 3가지"
    - 공통 기반을 직접 호출해 중간 단계 생략
    - 부모의 MRO와 실제 인스턴스의 MRO를 혼동
    - 알 수 없는 키워드를 중간 생성자에서 버림

다음 강의는 [03. 참조·순환·약한 참조](cycles-and-weak-references.md)입니다.

## 더 읽기

- [MRO 가이드 · C3 탐색 순서](https://docs.python.org/3.12/howto/mro.html)
- [내장 함수 · super](https://docs.python.org/3.12/library/functions.html#super)
- [언어 레퍼런스 · 클래스 인스턴스 생성](https://docs.python.org/3.12/reference/datamodel.html#object.__init__)
