# 05. 인스턴스·클래스·메서드

예상 소요 45분 · 선행 지식 중급 01·04강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    문서마다 다른 상태는 인스턴스에 두고, 호출 시 자동으로 전달할 객체에 따라 메서드를 선택합니다.

## 이번 강의의 목표

- 클래스에서 읽은 속성과 인스턴스에 저장한 속성을 구분한다.
- 바인딩된 메서드를 저장해 호출할 때 어떤 객체가 전달되는지 설명한다.
- 인스턴스 메서드, 클래스 메서드, 정적 메서드를 역할에 맞게 선택한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
class Check:
    findings = []

a = Check()
b = Check()
a.findings.append("heading")
a.findings = []
print(a.findings, b.findings)
```

두 목록에는 어떤 값이 남을까요? append와 대입은 각각 어느 객체에 영향을 줄까요?

## 이론 1. 인스턴스 상태와 클래스 상태

클래스 본문에서 만든 목록 `Check.findings`는 클래스에 저장됩니다. 예측 예에서 `a.findings`를 처음 읽으면 인스턴스에 그 이름이 없어 클래스의 목록을 얻습니다. `append`가 그 목록을 바꾸므로 `b.findings`에서도 `"heading"`이 보입니다. 이어 `a.findings = []`는 이 예에서 `a`에 새 속성을 저장합니다. 출력은 `[] ['heading']`입니다.

문서 검사기가 한 문서의 지적 사항을 기록하려면 `__init__` 안에서 `self.findings = []`를 실행해 문서마다 새 목록을 준비합니다. 클래스에는 여러 검사에서 공통으로 읽는 `source` 같은 기본 라벨을 둘 수 있습니다. 인스턴스에서 같은 이름에 대입하면 클래스 속성을 가리고, 인스턴스 속성을 지우면 다시 클래스 쪽에서 찾습니다. 여기서는 일반 속성의 읽기와 쓰기를 다룹니다. `property`처럼 속성 접근을 제어하는 경우에는 그 규칙도 적용됩니다.

!!! warning "흔한 오해"
    `a.findings.append(...)`와 `a.findings = [...]`를 각각 목록 변경과 이름 대입으로 읽으세요. 두 줄 모두 `a.findings`로 시작하지만 영향이 다릅니다.

## 이론 2. 함수에서 바인딩된 메서드로

클래스에 정의한 일반 함수 `add`를 `first.add`로 읽으면, 함수와 `first`가 묶인 메서드를 얻습니다. 따라서 `record = first.add`로 저장해도 `record("제목 누락")`은 `first`에 기록합니다. 이 예에서 같은 동작을 `DocumentCheck.add(first, "제목 누락")`로 명시할 수도 있습니다. `record.__self__`는 묶인 인스턴스, `record.__func__`는 원래 함수입니다.

`self`는 첫 매개변수에 붙이는 관례적인 이름입니다. 속성 접근으로 메서드가 만들어질 때 첫 인자로 줄 인스턴스가 정해집니다. 문서 검사에서 검사 결과를 받는 콜백에 `report.add`를 전달하면 콜백에는 어느 문서에 기록할지가 이미 정해져 있습니다.

!!! warning "흔한 오해"
    `first.add`는 나중에 부를 수 있는 메서드입니다. `first.add("제목 누락")`는 지금 호출한 결과입니다.

## 이론 3. 클래스와 정적 메서드

`@classmethod`는 첫 인자로 호출에 사용한 클래스 `cls`를 전달합니다. `PreviewCheck.from_path(...)`가 부모의 구현을 상속받은 경우에도 `cls`는 `PreviewCheck`입니다. 대체 생성 경로에서 `cls(path)`로 생성하면 호출한 하위 클래스의 타입을 유지할 수 있습니다. 이 예는 하위 클래스도 같은 생성 인자를 받는다는 계약을 사용합니다.

`@staticmethod`에는 인스턴스나 클래스가 자동으로 전달되지 않습니다. 여기서는 경로 문자열의 접미사만 검사하는 `accepts_path(path)`에 사용합니다. 문서 검사 CLI가 입력 경로를 받은 다음 대체 생성 메서드를 호출하면, 경로 조건을 확인한 후 문서별 기록 상태를 준비할 수 있습니다.

!!! warning "흔한 오해"
    `classmethod`에서 생성 타입을 `DocumentCheck`로 고정하면 하위 클래스에서 호출해도 기본 클래스 객체가 반환됩니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/classes-and-methods/demo.py
```

```python
--8<-- "examples/python-intermediate/classes-and-methods/demo.py"
```

```text
--8<-- "examples/python-intermediate/classes-and-methods/demo.expected"
```

두 문서 중 하나에만 기록하고, 클래스 기본값을 가렸다가 복원합니다. 대체 생성 메서드에 `.txt`를 전달하면 `ValueError`가 발생합니다. 이 예제에서 지원하는 소문자 `.md` 경로를 전달하면 `PreviewCheck`의 인스턴스를 얻습니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/classes-and-methods/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/classes-and-methods/practice_starter.py"
```

### 실습 1. 문서마다 기록 분리

두 검사 객체를 만들고 한 쪽의 `add`를 `record`에 저장하세요. `record`로 한 건을 추가한 뒤 두 목록을 비교하세요.

??? success "해설"
    `__init__`에서 `self.findings = []`를 실행합니다. `record`를 호출하면 묶인 인스턴스의 목록만 바뀝니다.

### 실습 2. 호출한 타입으로 생성

확장자 없는 이름을 받아 `.md`를 붙이는 `for_preview`를 구현하세요. `PreviewCheck.for_preview('draft')`의 타입과 경로를 확인하세요.

??? success "해설"
    클래스 메서드에서 `cls(stem + '.md')`를 반환하면 상속받은 호출에서도 `PreviewCheck`가 생성됩니다.

### 실습 3. 경로만 확인하는 메서드

소문자 `.md`로 끝나는 입력만 허용하는 `accepts_path`를 완성하세요. 클래스와 인스턴스를 통해 호출해 보세요.

??? success "해설"
    `@staticmethod`에서 `path.endswith('.md')`를 반환합니다. 두 접근 방식 모두 지정한 경로 한 개를 받습니다. 실제 파일의 존재 여부는 별도의 검사입니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/classes-and-methods/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/classes-and-methods/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/classes-and-methods/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 클래스 목록에 a.shared.append를 호출하면 b.shared에는 무엇이 보이나요?"
    ??? success "정답과 해설"
        두 객체에 인스턴스별 `shared`가 없으므로 같은 클래스 목록을 읽습니다. 그 목록에 추가한 값이 양쪽에서 보입니다.

??? question "Q2. a.source에 대입한 뒤 del a.source를 실행하면 무엇을 읽나요?"
    ??? success "정답과 해설"
        `a`에서 가리던 속성이 사라져 클래스의 `source` 기본값을 읽습니다. 클래스의 값은 두 연산 동안 그대로입니다.

??? question "Q3. add = a.add 뒤 add('heading')의 첫 인자는 무엇인가요?"
    ??? success "정답과 해설"
        바인딩된 메서드가 기억하는 `a`가 첫 인자로 들어갑니다. 이 예에서는 `Session.add(a, 'heading')`과 같은 동작입니다.

??? question "Q4. Preview.create가 상속받은 클래스 메서드에서 cls()를 부르면 어떤 타입인가요?"
    ??? success "정답과 해설"
        `cls`가 `Preview`이므로 `Preview`를 생성합니다.

??? question "Q5. 정적 메서드를 인스턴스로 부를 때 경로 외에 자동으로 전달되는 인자가 있나요?"
    ??? success "정답과 해설"
        경로만 전달됩니다. 클래스에서 접근하거나 인스턴스에서 접근해도 이 정적 메서드에 인자가 자동으로 추가되지 않습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 일반 클래스 속성은 여러 인스턴스에서 같은 객체로 읽힐 수 있다.
    2. 문서마다 필요한 목록은 `__init__`에서 새로 만든다.
    3. 바인딩된 메서드는 함수와 인스턴스를 함께 기억한다.
    4. 클래스 메서드는 호출에 사용한 클래스를 `cls`로 받는다.
    5. 정적 메서드에는 인스턴스와 클래스가 자동으로 전달되지 않는다.

!!! failure "가장 흔한 실수 3가지"
    - 클래스의 가변 목록에 문서별 데이터를 추가
    - 속성 대입과 속성이 가리키는 객체의 변경을 혼동
    - 대체 생성 메서드에서 기본 클래스 이름을 고정

다음 강의는 [06. 데이터 모델과 특수 메서드](special-methods.md)입니다.

## 더 읽기

- [튜토리얼 · 클래스와 인스턴스 변수](https://docs.python.org/3.12/tutorial/classes.html#class-and-instance-variables)
- [언어 레퍼런스 · 인스턴스 메서드](https://docs.python.org/3.12/reference/datamodel.html#instance-methods)
- [내장 함수 · classmethod](https://docs.python.org/3.12/library/functions.html#classmethod)
- [내장 함수 · staticmethod](https://docs.python.org/3.12/library/functions.html#staticmethod)
