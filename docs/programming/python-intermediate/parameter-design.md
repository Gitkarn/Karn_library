# 02. 함수 인자 설계와 가변 기본값

예상 소요 40분 · 선행 지식 중급 01강, Python 입문 07~08강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    함수 시그니처로 호출 규칙을 정하고 기본 객체를 정의할 시점과 상태를 새로 만들 시점을 구분합니다.

## 이번 강의의 목표

- 슬래시와 별표를 읽고 올바른 호출을 작성한다.
- 여러 호출에서 기본 목록을 공유하는 이유를 설명한다.
- 생략과 명시적 입력을 구분하고 호출 오류를 수정한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def keep(item, /, *, bucket=[]):
    bucket.append(item)
    return bucket

print(keep("draft"))
print(keep("review"))
```

두 번째 출력에 앞선 호출의 항목이 들어갈까요? `keep(item="draft")`는 같은 호출일까요?

## 이론 1. 시그니처가 허용하는 호출

파라미터는 함수 정의의 이름이고 인자는 호출 때 실제로 전달하는 값입니다. `def send(item, /, channel, *, urgent):`의 `item`은 위치 전용이고 `urgent`는 키워드 전용입니다. `channel`은 위치와 키워드 중 하나로 넘길 수 있습니다. 예를 들어 `send("draft", "inbox", urgent=True)`와 `send("draft", channel="inbox", urgent=True)`는 같은 세 곳에 인자를 연결합니다.

호출부에서 의미가 헷갈리기 쉬운 옵션에 키워드를 요구하면 값의 의도가 드러납니다. 위치 전용 이름은 키워드 호출 방식의 일부가 되지 않으므로 나중에 내부 이름을 바꿀 때 호출자가 그 이름을 사용하고 있을 가능성을 줄입니다. 별표 뒤 파라미터에도 기본값이 없다면 호출자가 반드시 값을 넘겨야 합니다.

!!! warning "흔한 오해"
    인자의 이름이나 위치가 시그니처와 어긋나면 일반 함수의 본문 실행 전에 `TypeError`가 납니다. 먼저 호출 형태를 고치고 같은 인자가 두 번 전달되는지도 확인하세요.

## 이론 2. 기본 객체를 만드는 시점

기본값 식은 해당 함수의 `def` 문을 실행할 때 평가됩니다. 따라서 예측 문제의 두 번째 줄은 `['draft', 'review']`를 출력합니다. `bucket.append`가 다음 호출에도 같은 기본 리스트를 사용하기 때문입니다. 함수가 인자 이름에 `bucket = []`로 다른 객체를 붙이는 것과 이미 연결된 객체를 수정하는 것을 구분하면 이 동작을 설명할 수 있습니다.

호출마다 독립적인 작업 공간을 쓰려면 `None`을 기본값으로 받고 `if bucket is None:` 안에서 리스트를 생성할 수 있습니다. 외부 리스트가 전달되면 같은 리스트를 수정하는 API인지, 그 리스트를 복사하여 결과만 주는 API인지 문서로 정하세요.

!!! warning "흔한 오해"
    `if not bucket:`은 호출자가 일부러 준 빈 리스트도 교체합니다. 빈 리스트도 수정해야 한다는 계약에서는 `is None`으로 검사합니다.

## 이론 3. 생략 표시와 인자 모으기

명시적으로 넘긴 `None`이 특별한 의미라면 기본값으로 쓸 표시 객체를 `UNSET = object()`로 한 번 만들고 `is UNSET`으로 검사합니다. 예를 들어 생략은 현재 소유자 유지, 명시적 `None`은 소유자 지우기로 나눌 수 있습니다.

`def stamp(*parts, prefix):`는 여분의 위치 인자를 튜플 `parts`로 모으고 `prefix`를 키워드 전용으로 받습니다. 선언의 `**options`는 나머지 키워드 인자를 딕셔너리로 모읍니다. 호출 쪽의 `*items`와 `**options`는 반대로 인자를 펼칩니다. 일반 함수는 펼친 뒤의 값도 시그니처에 맞춰 연결합니다.

!!! warning "흔한 오해"
    여분의 입력을 모으도록 선언하면 의미 있는 오타도 받아들일 수 있습니다. 허용하는 옵션이 정해져 있고 개수가 적다면 이름을 명시하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/parameter-design/demo.py
```

```python
--8<-- "examples/python-intermediate/parameter-design/demo.py"
```

```text
--8<-- "examples/python-intermediate/parameter-design/demo.expected"
```

잘못된 호출은 키워드 전용 `log`를 두 번째 위치로 넘깁니다. 예제는 오류 종류만 출력하고 `log=existing`으로 다시 호출합니다. `is` 비교는 사용자 목록이 그대로 사용됨을 확인합니다. 첫 줄의 두 인자 식은 출력 전에 모두 평가됩니다. 두 식이 같은 리스트를 반환하므로 두 표시 모두 `close`까지 포함합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/parameter-design/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/parameter-design/practice_starter.py"
```

### 실습 1. 호출마다 새 마커 목록

`add_marker`에서 생략 시 새 목록을 만들고 값을 추가하세요. 전달받은 빈 목록이 있으면 그 객체를 쓰세요.

??? success "해설"
    `markers is None`일 때만 생성합니다. 답안의 `is custom`은 빈 목록을 새 목록으로 바꿔 버리는 실수를 잡습니다.

### 실습 2. 생략과 지우기 분리

소유자를 생략하면 `keep`, 명시적으로 `None`을 넘기면 `clear`, 이름을 넘기면 그 이름을 반환하세요.

??? success "해설"
    `UNSET`을 동일성으로 먼저 검사하면 세 입력이 모두 분리됩니다.

### 실습 3. 가변 위치 인자와 필수 옵션

`stamp('draft', 'review', prefix='status')`가 `status: draft / review`를 반환하도록 작성하세요.

??? success "해설"
    `*parts`로 모은 튜플을 `join`에 전달하며, 콜론 앞에 붙일 값은 `prefix`라는 이름으로만 받습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/parameter-design/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/parameter-design/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/parameter-design/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 복습. 중첩 목록을 담은 리스트를 얕게 복사하면 어느 객체까지 새로 생기나요?"
    ??? success "정답과 해설"
        바깥 리스트만 새로 생깁니다. 안쪽 목록은 원본과 사본이 같은 객체를 참조합니다.

??? question "Q2. `make_call(item, /, *, mode)`를 호출할 때 두 값을 어떻게 전달해야 하나요?"
    ??? success "정답과 해설"
        `make_call('draft', mode='read')`처럼 씁니다. `item`은 위치, `mode`는 키워드로 전달해야 하며 둘 다 필수입니다.

??? question "Q3. 가변 기본 목록에 a, b를 순서대로 추가하는 두 호출의 반환값은?"
    ??? success "정답과 해설"
        첫 호출 직후에는 `['a']`, 두 번째 호출 직후에는 `['a', 'b']`입니다. 어느 반환 객체를 보관해도 이후 그 객체의 변경이 보입니다.

??? question "Q4. 호출자가 준 빈 목록을 유지하려면 어떤 조건으로 새 목록을 만들까요?"
    ??? success "정답과 해설"
        `if bag is None:`을 씁니다. 비어 있다는 이유만으로 주어진 객체를 교체할 필요는 없습니다.

??? question "Q5. 생략하면 그대로 유지하고 None을 받으면 지우는 함수는 생략을 어떻게 표시하나요?"
    ??? success "정답과 해설"
        `object()`로 만든 전용 표시를 기본값으로 한 번 등록하고 `is`로 검사합니다. 명시적 `None`은 다른 분기로 들어갑니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `/` 앞 인자는 이름 없이 위치로 준다.
    2. `*` 뒤의 일반 파라미터는 키워드로 받는다.
    3. 기본값 식은 해당 `def` 실행 중 평가한다.
    4. 가변 객체의 새 생성은 필요한 호출 안에서 한다.
    5. 생략이 별도 의미라면 전용 표시 객체를 쓴다.

!!! failure "가장 흔한 실수 3가지"
    - 키워드 전용 값을 위치에 추가
    - 기본 리스트에 상태를 의도치 않게 누적
    - 거짓으로 평가되는 빈 객체를 생략으로 취급

다음은 [03. 함수 객체·스코프·클로저](functions-and-closures.md)입니다. 함수가 바깥 이름에 접근하는 시점을 살펴봅니다.

## 더 읽기

- [파이썬 튜토리얼 · 기본 인자 값](https://docs.python.org/3.12/tutorial/controlflow.html#default-argument-values)
- [파이썬 튜토리얼 · 특수 파라미터](https://docs.python.org/3.12/tutorial/controlflow.html#special-parameters)
- [언어 레퍼런스 · 호출](https://docs.python.org/3.12/reference/expressions.html#calls)
