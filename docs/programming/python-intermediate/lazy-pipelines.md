# 09. 지연 처리 파이프라인

예상 소요 50분 · 선행 지식 중급 08강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    문서별 줄을 순서대로 합치고, 검사 결과를 요청하는 위치에서 읽기 범위를 정합니다.

## 이번 강의의 목표

- chain.from_iterable로 문서별 스트림을 순서대로 잇는다.
- islice의 한도와 필터 앞뒤 위치가 입력 소비에 미치는 영향을 예측한다.
- pairwise로 인접 항목을 비교하고 무한 입력에는 종료 조건을 둔다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
from itertools import chain, islice

lines = chain.from_iterable([iter(["title", ""]), iter(["body"])])
print(list(islice((line for line in lines if not line), 1)))
print(list(lines))
```

빈 줄 한 건을 얻고 나면 원래 줄 스트림의 어디에서 읽기를 이어갈까요?

## 이론 1. 문서별 스트림 이어 붙이기

[08강](iterables-and-generators.md)의 이터레이터를 문서 수만큼 얻었다면 `chain.from_iterable(sources)`로 하나의 흐름에 연결할 수 있습니다. 바깥 입력에서 첫 문서의 이터러블을 꺼내 끝까지 순회한 뒤 다음 입력으로 넘어갑니다. 이 예제는 합치기 전에 각 줄에 문서 이름과 1부터 시작하는 번호를 달아 출처를 유지합니다.

`chain(a, b)`는 입력을 인자로 하나씩 나열할 때 쓰고, `chain.from_iterable(sources)`는 입력들이 하나의 이터러블로 주어질 때 씁니다. `chain(*sources)`는 호출할 인자를 마련하면서 바깥 입력을 모두 펼칩니다. 바깥에서 문서 목록도 순차적으로 얻는 경우에는 `from_iterable`을 사용합니다.

!!! warning "흔한 오해"
    이어 붙인 입력은 순서대로 진행합니다. 첫 스트림이 무한하면 다음 스트림까지 도달할 수 없습니다.

## 이론 2. 어디에서 몇 건을 제한할까

`islice(results, 3)`은 순회할 때 결과를 최대 세 건까지 내보냅니다. 필터 뒤에 두면 지적 사항 세 건을 찾기 위해 원본 줄을 더 많이 읽을 수 있습니다. 필터 앞에 두어 `islice(lines, 3)`의 결과만 검사하면 입력을 최대 세 줄까지 읽습니다.

예측 코드의 첫 출력은 `['']`입니다. 필터가 `title`과 빈 줄을 소비했고 `lines`에는 `body`가 남아 두 번째로 `['body']`가 출력됩니다. 같은 바탕 이터레이터에서 미리보기 뒤에 처리를 계속하면 미리 본 건을 전체 개수에 포함할지 결정해야 합니다.

!!! warning "흔한 오해"
    islice의 한도는 그 단계가 내보내는 항목 수를 제한합니다. 필터 뒤에 둔 한도만으로 파일 읽기 횟수나 시간을 제한할 수 없습니다.

## 이론 3. 인접 비교와 종료 조건

`pairwise(numbers)`는 입력에서 이웃한 두 항목씩 겹쳐 전달합니다. `[2, 3, 5]`에서는 `(2, 3)`, `(3, 5)` 순서입니다. 문서별 빈 줄 번호에 적용한 뒤 오른쪽 번호가 왼쪽보다 1 큰 쌍을 고르면 이어진 빈 줄을 찾을 수 있습니다. 문서 경계를 넘는 쌍을 피하려면 문서별로 비교합니다.

`count(1)`은 1부터 정수를 끝없이 내보내므로 `list(islice(count(1), 3))`처럼 유한한 범위만 저장합니다. 검사 CLI에서도 미리보기와 전체 검사에 서로 다른 소비 범위를 줄 수 있습니다.

!!! warning "흔한 오해"
    지연 평가만으로 메모리 사용이 항상 작아지는 것은 아닙니다. 결과를 쌓는 list와 정렬 같은 후속 단계의 비용도 포함해 판단합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/lazy-pipelines/demo.py
```

```python
--8<-- "examples/python-intermediate/lazy-pipelines/demo.py"
```

```text
--8<-- "examples/python-intermediate/lazy-pipelines/demo.expected"
```

첫 출력 `ready`까지는 줄을 요청하지 않습니다. 미리보기 한 건을 위해 첫 문서에서 두 줄을 읽습니다. 뒤이어 같은 이터레이터를 순회하므로 첫 문서의 남은 줄과 두 번째 문서의 줄을 방문합니다. 마지막 출력에는 미리보기에서 이미 전달한 지적 사항이 빠져 있습니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/lazy-pipelines/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/lazy-pipelines/practice_starter.py"
```

### 실습 1. 미리보기 한도 정하기

`preview`가 검사 결과를 최대 `limit`개 반환하도록 구현하세요. 0과 빈 입력도 시험하세요.

??? success "해설"
    빈 줄을 걸러 내는 `blank_findings(documents)`를 `islice(..., limit)`로 감싼 뒤 목록으로 만듭니다. 한도가 0이면 결과를 요청하지 않습니다.

### 실습 2. 이어진 공백 줄 찾기

한 문서에서 얻은 공백 줄 번호를 한 번 순회해 연속된 줄 번호 쌍을 내보내세요. `[2, 3, 5, 6]`으로 확인하세요.

??? success "해설"
    `pairwise`가 만든 `left, right`마다 `right == left + 1`일 때만 쌍을 내보냅니다. 답은 `(2, 3)`과 `(5, 6)`입니다.

### 실습 3. 무한 순번에서 필요한 만큼 꺼내기

`count(1)`을 사용해 처음 `size`개의 보고서 순번을 반환하세요.

??? success "해설"
    `islice(count(1), size)`를 목록으로 바꿉니다. 음수 한도는 `ValueError`로 거절되므로 CLI에서는 음수인지 미리 검사할 수 있습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/lazy-pipelines/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/lazy-pipelines/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/lazy-pipelines/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 여러 문서의 스트림을 이으면 어느 문서를 먼저 읽나요?"
    ??? success "정답과 해설"
        첫 문서의 스트림을 다 읽고 다음 문서를 방문합니다.

??? question "Q2. 빈 줄 한 건을 요청하면 원본도 한 줄만 읽나요?"
    ??? success "정답과 해설"
        첫 빈 줄이 나올 때까지 필요한 원본 줄을 요청합니다. 원본이 먼저 끝나면 결과를 얻지 못합니다.

??? question "Q3. 미리보기 뒤에 같은 결과 이터레이터를 순회하면 무엇을 얻나요?"
    ??? success "정답과 해설"
        미리보기 이후에 남은 결과를 얻습니다. 전체에 미리보기를 포함하려면 그 결과를 따로 보존하거나 새 입력에서 다시 검사합니다.

??? question "Q4. pairwise에 항목 하나만 전달하면 쌍이 만들어지나요?"
    ??? success "정답과 해설"
        인접한 두 값이 필요하므로 쌍이 만들어지지 않습니다.

??? question "Q5. count에서 처음 세 번호를 얻으려면 어디에 한도를 두나요?"
    ??? success "정답과 해설"
        `islice(count(1), 3)`을 순회해 유한한 범위의 결과만 소비합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. chain.from_iterable은 각 입력을 순서대로 연결한다.
    2. 필터는 일치하는 항목을 찾을 때까지 여러 입력을 소비할 수 있다.
    3. islice의 위치가 한도를 적용할 대상을 결정한다.
    4. pairwise는 인접한 두 항목씩 내보낸다.
    5. 무한 입력을 저장하거나 집계할 때는 먼저 소비 범위를 제한한다.

!!! failure "가장 흔한 실수 3가지"
    - 미리보기에서 소비한 항목을 전체 개수에서 빠뜨림
    - 결과 한도를 입력 줄 수 한도로 해석
    - count 전체를 list에 전달

[10. 컨텍스트 매니저](context-managers.md)에서는 이처럼 지연된 읽기를 파일이 열려 있는 동안 끝내고 정상·실패 경로에서 자원을 정리합니다.

## 더 읽기

- [itertools · chain.from_iterable](https://docs.python.org/3.12/library/itertools.html#itertools.chain.from_iterable)
- [itertools · islice](https://docs.python.org/3.12/library/itertools.html#itertools.islice)
- [itertools · pairwise](https://docs.python.org/3.12/library/itertools.html#itertools.pairwise)
- [itertools · count](https://docs.python.org/3.12/library/itertools.html#itertools.count)
