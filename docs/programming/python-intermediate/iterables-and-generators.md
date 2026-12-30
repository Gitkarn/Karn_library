# 08. Iterable·Iterator·Generator

예상 소요 50분 · 선행 지식 입문 04강, 중급 07강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    입력의 순회 가능 여부와 결과의 소비 위치를 구분해 검사 결과를 필요한 횟수만 순회합니다.

## 이번 강의의 목표

- Iterable과 Iterator의 역할을 iter와 next로 구분한다.
- yield 앞뒤 동작과 이터레이터의 소진 시점을 예측한다.
- 입력 재생성, 결과 저장, 한 번의 순회 중 집계의 비용을 판단한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
lines = ["title", "", "body"]
stream = iter(lines)
print(next(stream))
print(list(stream))
print(list(stream))
```

첫 항목을 꺼내고 난 뒤, 두 번의 list 호출은 각각 어떤 목록을 만들까요?

## 이론 1. 순회할 수 있는 입력과 진행 위치

`iter(obj)`로 이터레이터를 얻을 수 있으면 그 객체는 순회 가능한 입력입니다. 보통 `__iter__`를 사용합니다. 파이썬은 지원되는 경우 0부터 인덱스에 접근하는 시퀀스 프로토콜로도 순회할 수 있습니다. 리스트의 `iter(lines)`는 각각 독립적인 이터레이터를 만듭니다. 이터레이터는 `__next__`로 값을 전달하면서 진행 위치를 관리하며, 자신의 `__iter__`는 자기 자신을 반환합니다.

`for`는 입력의 이터레이터를 얻고 다음 값을 계속 요청하다가 `StopIteration`에서 멈춥니다. `next(stream, default)`를 쓰면 소진을 예외 대신 기본값으로 관찰할 수 있습니다. 예측 예에서는 `title`, `['', 'body']`, `[]`가 출력됩니다. `list(stream)`이 첫 호출에서 남은 항목을 끝까지 소비합니다.

!!! warning "흔한 오해"
    `iter(stream)`을 다시 호출해도 이터레이터의 현재 위치에서 진행합니다. `iter(lines)`처럼 재순회 가능한 원본으로 돌아가야 독립적인 위치를 얻습니다.

## 이론 2. yield와 지연 실행

`yield`를 포함한 이 예의 함수 `long_lines`를 호출하면 제너레이터 객체를 얻습니다. 본문은 아직 실행되지 않습니다. `next` 또는 `for`가 값을 요청하는 시점에 실행을 시작해 첫 `yield`에 도달한 값을 내보낸 뒤 멈춥니다. 다음 요청에서 지역 변수와 실행 위치를 유지한 채 이어서 실행합니다. 함수가 끝나면 제너레이터는 소진되어 이후 `next`에서도 `StopIteration`을 냅니다.

예제는 그때그때 읽은 줄 번호를 먼저 출력합니다. 첫 요청에 곧바로 결과가 없는 경우에도 조건에 맞는 줄까지 여러 입력을 읽을 수 있습니다. `list(stream)`은 그 뒤 남은 결과를 전부 요청합니다.

!!! warning "흔한 오해"
    함수 호출 인자를 계산하는 작업은 호출하는 쪽에서 수행합니다. 지연 실행의 설명은 제너레이터 함수의 본문에 해당합니다.

## 이론 3. 재생성·저장·한 번의 순회

문서 검사 CLI에서 결과의 상세 행을 표시하고 개수도 필요하다고 가정합시다. 출력과 집계를 같은 순회 안에서 처리하면 이미 읽은 항목을 다시 요구하지 않습니다. 각각의 단계에서 결과 전체가 필요하다면 유한한 입력에 대해 `list`나 `tuple`로 결과를 한 번 저장해 재사용할 수 있습니다. 저장 비용은 결과 건수에 따라 늘어납니다.

입력이 리스트처럼 다시 읽을 수 있고 같은 값을 유지한다면 `long_lines(lines, limit)`를 다시 호출해 처음부터 계산할 수 있습니다. 검사 비용은 반복되고, 읽기 중에 부수 효과가 있다면 그 효과도 반복될 수 있습니다. 이미 소비한 파일 이터레이터를 그대로 넘겨 새 제너레이터를 만들면 파일의 위치는 초기화되지 않습니다. 새로 열어 다시 읽을 수 있는 입력인지, 한 번만 들어오는 표준 입력인지에 따라 CLI의 정책을 정합니다.

!!! warning "흔한 오해"
    Iterable이라고 해서 모든 입력이 반복해서 같은 값을 생성하지는 않습니다. 소비 후에도 순회가 필요한 함수는 입력 요구사항이나 결과 저장 비용을 명시합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/iterables-and-generators/demo.py
```

```python
--8<-- "examples/python-intermediate/iterables-and-generators/demo.py"
```

```text
--8<-- "examples/python-intermediate/iterables-and-generators/demo.expected"
```

초기 호출에서는 줄을 방문하지 않습니다. 첫 `next`가 두 번째 줄까지 방문한 뒤 한 건을 내보내며, `list(stream)`이 세 번째 줄을 소비합니다. 소진된 객체의 `StopIteration`을 확인한 뒤 입력 목록에서 검사를 다시 만들어 결과를 저장합니다. 저장한 목록으로 개수와 줄 번호를 모두 얻습니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/iterables-and-generators/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/iterables-and-generators/practice_starter.py"
```

### 실습 1. 재순회 가능한 객체 만들기

`DocumentLines`에서 이터레이터 두 개를 얻고 각각 첫 줄부터 시작하는지 확인하세요.

??? success "해설"
    `__iter__` 호출마다 저장한 튜플에서 `iter(self.lines)`를 호출합니다. 각 이터레이터는 독립적으로 진행합니다.

### 실습 2. 공백 줄 번호 생성

빈 문자열과 공백만 있는 줄의 번호를 차례로 돌려주는 `blank_line_numbers`를 구현하세요.

??? success "해설"
    1부터 번호를 붙이고 `not line.strip()`을 만족할 때만 `yield number`를 실행합니다.

### 실습 3. 개수와 줄 번호 반환

한 번만 소비할 수 있는 입력에서도 `summarize`가 공백 줄 개수와 번호 목록을 함께 반환하게 하세요. 빈 입력도 시험하세요.

??? success "해설"
    `list(blank_line_numbers(lines))`를 한 번 만들고 그 목록에서 `len`을 구합니다. 빈 입력이면 `(0, [])`입니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/iterables-and-generators/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/iterables-and-generators/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/iterables-and-generators/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 같은 리스트로 iter를 두 번 호출해 각각 next를 쓰면 어느 값을 읽나요?"
    ??? success "정답과 해설"
        두 이터레이터가 독립적이므로 각각 첫 항목을 읽습니다.

??? question "Q2. 이미 진행한 이터레이터에 iter를 호출하면 어느 위치인가요?"
    ??? success "정답과 해설"
        같은 객체를 반환하므로 진행 중인 위치를 공유합니다. 다음 값을 요청하면 남은 항목을 읽습니다.

??? question "Q3. 소진된 이터레이터에 for로 순회하거나 next(a, end)를 호출하면 무엇을 얻나요?"
    ??? success "정답과 해설"
        `for`의 본문은 한 번도 실행되지 않습니다. `next(a, end)`는 소진을 나타내는 기본값 `end`를 반환합니다.

??? question "Q4. 제너레이터 함수를 호출할 때 본문의 방문 기록이 즉시 남나요?"
    ??? success "정답과 해설"
        호출 시에는 제너레이터 객체를 받습니다. 첫 `next`에서 본문이 실행되어 첫 결과까지 필요한 줄을 방문합니다.

??? question "Q5. 같은 소진된 입력 이터레이터로 제너레이터를 다시 만들면 처음 값부터 읽나요?"
    ??? success "정답과 해설"
        같은 입력의 진행 위치를 사용하므로 재순회가 되지 않습니다. 새 입력 이터레이터를 얻거나 이전 순회에서 결과를 저장해야 합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 리스트 같은 컬렉션은 여러 독립 이터레이터를 만들 수 있다.
    2. 이터레이터는 현재 위치에서 진행하고 소진될 때 `StopIteration`을 낸다.
    3. 제너레이터는 값을 요청할 때 본문을 진행하고 `yield`에서 멈춘다.
    4. `list(stream)`은 남은 항목을 모두 소비한다.
    5. 입력 재생성, 결과 저장, 한 번의 순회 중 집계를 용도에 맞게 고른다.

!!! failure "가장 흔한 실수 3가지"
    - `iter(iterator)`로 진행 위치를 초기화하려 함
    - 첫 순회에서 전체를 소비한 뒤 같은 결과를 다시 요청
    - 크기를 알 수 없는 입력 전체를 목록으로 저장

[09. 지연 처리 파이프라인](lazy-pipelines.md)에서는 문서별 입력을 이어 붙이고 미리보기와 전체 검사에서 각각 얼마나 소비할지 정합니다.

## 더 읽기

- [내장 자료형 · 이터레이터 프로토콜](https://docs.python.org/3.12/library/stdtypes.html#iterator-types)
- [내장 함수 · iter](https://docs.python.org/3.12/library/functions.html#iter)
- [내장 함수 · next](https://docs.python.org/3.12/library/functions.html#next)
- [언어 레퍼런스 · yield 표현식](https://docs.python.org/3.12/reference/expressions.html#yield-expressions)
