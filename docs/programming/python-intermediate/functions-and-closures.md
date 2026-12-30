# 03. 함수 객체·스코프·클로저

예상 소요 40분 · 선행 지식 중급 01~02강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    함수는 전달하고 반환할 수 있는 객체이며, 클로저는 함수를 둘러싼 스코프의 이름에 계속 접근할 수 있습니다.

## 이번 강의의 목표

- 함수 객체를 인자로 전달하고 결과와 구분한다.
- 이름을 읽거나 다시 연결할 때 적용되는 스코프를 찾는다.
- 반복에서 만든 클로저의 늦은 조회를 재현하고 수정한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def make_tags():
    return [lambda: tag for tag in ("draft", "final")]

first, second = make_tags()
print(first(), second())
```

호출할 때 `first`와 `second`는 각기 어떤 이름을 읽을까요?

## 이론 1. 함수를 값으로 전달하기

`def`를 실행하면 함수 객체가 만들어져 이름에 연결됩니다. 함수의 본문은 그 함수를 호출할 때 실행됩니다. `action = str.upper`에서 `action`은 호출할 수 있는 객체를 가리킵니다. `action("draft")`를 평가하면 그 결과인 `"DRAFT"`가 나옵니다. 다른 함수에 `action`을 넘기면 호출 시점과 입력은 받은 함수가 정할 수 있습니다.

예제의 `apply(operation, text)`에서 `operation`은 호출자가 넘긴 동작을 가리킵니다. 같은 `apply` 호출 구조에 `str.lower`나 문자열을 감싸는 함수를 넘겨 다른 결과를 얻을 수 있습니다. 동작을 바꾸는 지점이 인자로 드러나므로 작은 처리 단위를 독립적으로 시험하기도 쉬워집니다.

!!! warning "흔한 오해"
    함수를 넘길 자리에 `operation(text)`를 쓰면 먼저 호출한 뒤 그 결과를 넘깁니다. 나중에 호출하려면 함수 객체를 인자로 전달하세요.

## 이론 2. 스코프와 다시 바인딩하기

일반 함수 본문에서 이름을 읽을 때는 지역, 감싼 함수, 모듈 전역, 내장 이름의 순서로 규칙을 이해할 수 있습니다. 함수의 어느 위치에서든 대입으로 바인딩하는 이름은 `global`이나 `nonlocal` 선언이 없는 한 그 함수의 지역 이름으로 처리됩니다. 따라서 바깥의 `count`를 보고 `count += 1`을 쓰면 초기화되지 않은 내부 지역 이름을 먼저 읽으려다 `UnboundLocalError`가 날 수 있습니다.

`nonlocal count`는 감싼 함수 스코프에서 이미 바인딩된 가장 가까운 `count`에 연결하도록 지시합니다. 그 이름이 가리키는 리스트에 `append`만 하는 연산은 리스트를 변경합니다. 이름 자체를 다른 객체에 연결할 때와 구분하면 `nonlocal`이 필요한 경우를 판별할 수 있습니다.

!!! warning "흔한 오해"
    `nonlocal`은 모듈 전역에서 이름을 만드는 선언이 아닙니다. 바깥 함수에 해당 바인딩이 있어야 합니다. 전역 재바인딩에는 별도의 `global` 선언이 쓰입니다.

## 이론 3. 클로저와 늦은 조회

클로저를 반환하면 바깥 함수 호출이 끝나도 내부 함수가 참조하는 바인딩을 사용할 수 있습니다. 예를 들어 `make_counter()`를 두 번 호출하면 두 호출의 `count`가 독립적입니다. 한 반환값을 두 이름에 붙인 경우에는 같은 함수가 같은 상태를 갱신합니다.

예측 문제의 두 함수는 한 번의 컴프리헨션에서 같은 `tag` 바인딩을 참조합니다. 호출 시점에는 마지막 값이 남아 있으므로 `final final`이 출력됩니다. `lambda tag=tag: tag`로 바꾸면 함수 생성 시점에 기본값을 기록합니다. 각 항목을 별도의 팩토리 호출에 넘겨 바깥 함수의 독립 바인딩을 만드는 방법도 있습니다.

!!! warning "흔한 오해"
    기본값에 담는 것은 그때 얻은 객체입니다. 해당 객체가 가변이고 이후 내용이 바뀌면 기본값을 쓰는 함수에서도 바뀐 내용이 보입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/functions-and-closures/demo.py
```

```python
--8<-- "examples/python-intermediate/functions-and-closures/demo.py"
```

```text
--8<-- "examples/python-intermediate/functions-and-closures/demo.expected"
```

두 함수 객체의 별칭을 호출하면 첫 번째 카운터가 두 번 진행되고, 두 번째 카운터는 1부터 시작합니다. 뒤이어 늦은 이름 조회가 두 번 `final`을 만드는 모습을 보고, 생성 시 기본값을 설정한 결과와 비교합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/functions-and-closures/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/functions-and-closures/practice_starter.py"
```

### 실습 1. 동작을 인자로 받는 정규화

`normalize(' draft ', str.upper)`가 공백을 제거하고 대문자 결과를 반환하도록 만드세요.

??? success "해설"
    `text.strip()`의 결과를 `operation`에 전달합니다. 호출자는 같은 자리에서 `str.lower`로 교체할 수 있습니다.

### 실습 2. 독립 누적기 두 개

누적 함수 두 개를 만들고 첫 함수에 2와 3, 두 번째 함수에 7을 전달하세요.

??? success "해설"
    `nonlocal total`로 바깥 바인딩을 수정하면 결과가 2, 5, 7입니다. 두 상태는 각각의 `make_total()` 호출에서 생깁니다.

### 실습 3. 이름별 표시 함수

두 이름을 받아 나중에 `[draft]`와 `[final]`을 반환하는 함수 목록을 구성하세요.

??? success "해설"
    `make_label(name)`을 각 원소에서 호출합니다. 매번 별도의 파라미터 바인딩을 만들기 때문에 마지막 이름을 공유하는 문제가 없습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/functions-and-closures/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/functions-and-closures/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/functions-and-closures/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 복습. 같은 가변 기본 목록을 생략한 두 호출은 같은 목록을 얻나요?"
    ??? success "정답과 해설"
        같은 함수 객체의 같은 기본 인자를 쓰므로 그렇습니다. 예제에서 본문은 기본 목록을 그대로 반환합니다.

??? question "Q2. 다른 함수가 호출하도록 대문자 변환을 넘길 때는 어떤 객체를 넘기나요?"
    ??? success "정답과 해설"
        `str.upper`를 넘깁니다. 받는 쪽이 문자열을 정해 그 객체를 호출합니다.

??? question "Q3. 바깥 count가 있어도 선언 없이 내부에서 count += 1을 하면 어떤 오류가 날 수 있나요?"
    ??? success "정답과 해설"
        `UnboundLocalError`입니다. 대입 때문에 내부의 지역 이름으로 결정되었고 덧셈 전에 읽을 값이 없습니다. 이 예에서는 `nonlocal count`로 복구합니다.

??? question "Q4. 컴프리헨션에서 a, b로 만든 lambda: name 두 개를 나중에 호출하면?"
    ??? success "정답과 해설"
        두 결과 모두 `b`입니다. 두 함수가 같은 바인딩을 호출 시점에 읽습니다.

??? question "Q5. lambda name=name: name은 각 값을 언제 정하나요?"
    ??? success "정답과 해설"
        각 람다 표현식이 평가되어 함수가 만들어지는 시점에 기본값 식을 평가합니다. 예제에서는 순서대로 `a`, `b`를 얻습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 함수 이름은 함수 객체와 연결된다.
    2. 괄호로 호출하면 반환값을 얻는다.
    3. 함수의 대입은 기본적으로 지역 바인딩을 만든다.
    4. `nonlocal`로 감싼 함수의 바인딩을 다시 연결한다.
    5. 같은 반복의 클로저가 같은 이름을 늦게 읽을 수 있다.

!!! failure "가장 흔한 실수 3가지"
    - 콜백 자리에서 먼저 함수를 실행
    - 내부 대입 전에 바깥 지역 이름을 읽을 수 있다고 가정
    - 반복에서 만든 모든 함수가 서로 다른 바인딩을 갖는다고 가정

다음은 [04. 데코레이터와 wraps](decorators-and-wraps.md)입니다. 함수를 감싸고 바깥에서 원래 동작을 호출합니다.

## 더 읽기

- [언어 레퍼런스 · 이름 해석](https://docs.python.org/3.12/reference/executionmodel.html#resolution-of-names)
- [언어 레퍼런스 · 함수 정의](https://docs.python.org/3.12/reference/compound_stmts.html#function-definitions)
- [파이썬 자주 묻는 질문 · 반복에서 정의한 람다](https://docs.python.org/3.12/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result)
