# 04. 데코레이터와 wraps

예상 소요 45분 · 선행 지식 중급 02~03강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    함수의 앞뒤에 같은 일을 덧붙이되 인자·결과·예외와 함수 정보를 호출자에게 전달합니다.

## 이번 강의의 목표

- 데코레이터 적용과 래퍼 호출의 시점을 구분한다.
- 여러 데코레이터의 적용 및 호출 순서를 예측한다.
- wraps로 함수 정보를 보존하고 호출 오류를 진단한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def mark(function):
    print("apply")
    return function

@mark
def render():
    print("body")
```

정의 직후 무엇이 출력될까요? 나중에 `render()`를 호출하면 무엇이 추가로 보일까요?

## 이론 1. 정의할 때 적용, 실행할 때 호출

데코레이터 표현식은 함수가 정의될 때 평가됩니다. 평가로 얻은 호출 가능 객체가 새 함수 객체를 인자로 받아 반환한 값을 원래 함수 이름에 연결합니다. 예측 예에서는 `apply`만 먼저 나오고 이후 `render()`를 부르면 `body`가 나옵니다. 한 개의 `@mark`는 결과 측면에서 `render = mark(render)`와 비슷합니다. 데코레이터 문법에서는 적용 전 함수가 그 이름에 임시로 연결되는 단계를 가정하면 안 됩니다.

여러 줄로 `@outer`, `@inner`를 적으면 표현식은 위에서 아래로 평가되고, 적용은 `outer(inner(원래 함수))`의 안쪽부터 이뤄집니다. 두 함수가 모두 원래 동작을 한 번 부르는 래퍼라면 호출은 바깥 래퍼에서 시작해 안쪽과 본문으로 들어갑니다. `@mark("outer", events)`처럼 쓰면, 괄호 안 값으로 데코레이터를 만드는 팩토리가 먼저 실행됩니다.

!!! warning "흔한 오해"
    적용 순서와 호출 순서를 하나로 외우면 로그의 순서를 잘못 예상하게 됩니다. 정의 시점과 호출 시점의 로그를 따로 표시해 보세요.

## 이론 2. 호출 계약을 전달하는 래퍼

이 강의의 동기 함수용 래퍼는 `*args`와 `**kwargs`로 실제 인자를 모아 원래 함수 호출에 펼칩니다. 원래 함수가 정한 위치 전용·키워드 전용 제약은 그 함수에 인자가 연결될 때 적용됩니다. 래퍼의 `return function(*args, **kwargs)`는 반환값을 호출자에게 돌려줍니다. `return`을 빠뜨리면 원래 결과가 계산되어도 호출자 쪽에는 `None`이 돌아갑니다.

예외 처리를 추가할 때에도 원래 계약이 중요합니다. 호출 전후에 기록만 남기는 래퍼는 오류를 잡아 정상 결과로 바꾸지 않아야 합니다. 실패에도 종료를 기록하려면 예제처럼 `try`와 `finally`를 씁니다. 정리 작업 자체가 예외를 내면 기존 예외를 가릴 수 있으므로 정리의 실패 정책도 따로 정해야 합니다.

!!! warning "흔한 오해"
    래퍼가 인자를 받을 수 있다고 해서 원래 함수도 그 호출을 허용하는 것은 아닙니다. 본문 진입 전 래퍼의 로그가 출력된 뒤에도 원래 함수의 인자 연결이 실패할 수 있습니다.

## 이론 3. wraps와 함수 정보

래퍼를 그대로 반환하면 사용자에게 보이는 `__name__`과 `__doc__`은 래퍼의 정보가 됩니다. `@wraps(function)`은 `functools.update_wrapper`를 적용해 원래 함수의 이름과 문서 문자열 등 메타데이터를 가져오고 `__wrapped__`로 감싼 함수에 접근할 수 있게 합니다.

`inspect.signature`는 기본적으로 `__wrapped__`를 따라가므로 예제의 `title`에서 `(text, /, *, suffix='!')`를 표시합니다. `follow_wrapped=False`로 이 예제의 래퍼 자체를 검사하면 `(*args, **kwargs)`가 보입니다. 원래 동작을 잘 전달했는지는 유효한 인자로 호출해 값을 확인하고 잘못된 호출이 같은 오류로 이어지는지도 시험하세요.

!!! warning "흔한 오해"
    표시된 시그니처와 실제 인자를 전달하는 코드가 둘 다 맞아야 합니다. `wraps`를 붙여도 인자를 누락하거나 예외를 삼키는 래퍼의 구현은 그대로입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/decorators-and-wraps/demo.py
```

```python
--8<-- "examples/python-intermediate/decorators-and-wraps/demo.py"
```

```text
--8<-- "examples/python-intermediate/decorators-and-wraps/demo.expected"
```

예제는 원래 함수 이름과 문서 문자열, 시그니처를 표시합니다. `suffix`를 위치로 넘기면 `TypeError`가 발생하고, 이를 `suffix='?'`로 다시 전달하면 원래 반환값 `Draft?`를 얻습니다. 호출 로그가 실패와 성공 양쪽에 나타나는 이유는 원래 함수에 인자를 전달하기 전에 기록하기 때문입니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/decorators-and-wraps/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/decorators-and-wraps/practice_starter.py"
```

### 실습 1. 호출 정보 유지

`preserve`가 반환한 함수에서 이름과 시그니처를 확인하세요. 위치 전용 인자와 키워드 전용 인자를 가진 함수를 감싸 보세요.

??? success "해설"
    `wraps`로 함수 정보를 연결하고 `return function(*args, **kwargs)`로 호출을 전달하면 정보와 결과가 함께 보존됩니다.

### 실습 2. 겹친 데코레이터의 로그

라벨과 기록 목록을 받는 `mark`를 만들고 두 개를 겹쳐 호출 순서를 확인하세요.

??? success "해설"
    내부 함수에 `outer`와 `inner`를 각각 캡처합니다. 바깥 래퍼의 기록이 찍힌 뒤 안쪽 래퍼가 실행됩니다.

### 실습 3. 실패해도 종료 기록

호출이 성공하거나 `ValueError`가 나더라도 마지막에 `end`가 기록되도록 `audit`를 완성하세요.

??? success "해설"
    `finally`는 반환 진행 중에도 예외 전파 중에도 실행됩니다. 호출부가 빈 입력의 `ValueError`를 잡고 `end`까지 출력합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/decorators-and-wraps/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/decorators-and-wraps/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/decorators-and-wraps/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 복습. outer('a')와 outer('b')에서 만든 클로저가 각기 다른 값을 돌려주는 이유는?"
    ??? success "정답과 해설"
        팩토리를 호출할 때마다 파라미터 `label`의 바인딩이 새로 생기고 해당 호출에서 만든 함수가 그것을 참조합니다.

??? question "Q2. `@mark('outer')`, `@mark('inner')` 순서로 적으면 언제 어떤 차례로 평가하고 적용하나요?"
    ??? success "정답과 해설"
        정의하는 동안 표현식은 outer, inner 순서로 평가합니다. 얻은 데코레이터를 함수에 적용할 때는 inner, outer 순서입니다.

??? question "Q3. 두 래퍼가 호출 전에 자신의 라벨을 기록한 뒤 본문을 부르면?"
    ??? success "정답과 해설"
        `outer`, `inner`, 본문 순서입니다. 함수 이름이 연결된 바깥 래퍼부터 실행합니다.

??? question "Q4. wraps를 붙인 래퍼의 기본 inspect.signature 호출과 follow_wrapped=False는 무엇을 보여 주나요?"
    ??? success "정답과 해설"
        이 예에서 기본값은 감싼 원래 함수의 시그니처를, `False`일 때는 래퍼의 `(*args, **kwargs)`를 표시합니다.

??? question "Q5. suffix가 키워드 전용일 때 render('a', '?')는 래퍼가 있어도 어떤 결과인가요?"
    ??? success "정답과 해설"
        원래 함수 호출의 인자 연결 단계에서 `TypeError`가 납니다. `render('a', suffix='?')`로 복구할 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 데코레이터는 정의 시점에 적용된다.
    2. 여러 데코레이터는 안쪽부터 함수에 적용한다.
    3. 래퍼는 호출 인자와 결과를 직접 전달한다.
    4. `finally`는 예외가 전파되는 경우에도 실행된다.
    5. `wraps`가 붙은 함수는 원본을 가리키는 `__wrapped__`를 제공한다.

!!! failure "가장 흔한 실수 3가지"
    - 데코레이터 안에서 원래 함수의 본문을 미리 호출
    - 사이에서 원래 함수의 반환값을 잃음
    - 메타데이터 복사를 호출 검증으로 착각

현재 공개 강의를 마쳤습니다. [중급 학습 경로의 05. 인스턴스·클래스·메서드](index.md#학습-경로)는 집필 예정입니다.

## 더 읽기

- [언어 레퍼런스 · 함수 정의와 데코레이터](https://docs.python.org/3.12/reference/compound_stmts.html#function-definitions)
- [표준 라이브러리 · functools.wraps](https://docs.python.org/3.12/library/functools.html#functools.wraps)
- [표준 라이브러리 · inspect.signature](https://docs.python.org/3.12/library/inspect.html#inspect.signature)
