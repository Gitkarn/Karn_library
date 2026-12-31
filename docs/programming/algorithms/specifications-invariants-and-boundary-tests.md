# 01. 명세·불변식·경계 테스트

예상 소요 40분 · 선행 지식 [자료구조 01강 추상 자료형과 연산 비용](../data-structures/abstract-data-types-and-complexity.md), [Python 함수](../python/functions.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    반환값을 먼저 정의하고, 매 반복에서 이미 처리한 범위를 문장으로 적으면 종료 시점의 결과를 설명할 수 있다.

## 이번 강의의 목표

- 입력의 전제와 반환값이 만족해야 할 조건을 구분한다.
- 양수 개수를 세는 반복의 초기화·유지·종료를 설명한다.
- 경계 입력을 작게 만들어 비교 조건과 반복 범위를 검사한다.

## 먼저 예측해 보기

다음 입력에서 양수는 몇 개인가? 0을 센 결과와 첫 양수만 확인한 결과를 각각 적어 본다.

~~~text
인덱스   0   1   2   3
입력     3   0  -2   5
조건     값 > 0
~~~

## 이론 1. 입력·출력 명세

함수 `count_positive(values)`의 입력은 정수 리스트다. 함수는 리스트를 바꾸지 않고, 값이 0보다 큰 **원소의 개수**를 정수로 반환한다. 같은 양수가 여러 번 나오면 각 위치를 센다. 빈 리스트의 결과는 0이다. 이 조건에서는 예측 문제의 3과 5만 세므로 결과가 2다. 0을 포함하면 3, 첫 양수에서 멈추면 1이 된다.

| 구분 | 함수가 맡는 조건 |
|---|---|
| 전제 조건 | 호출자는 정수 리스트를 넘긴다. 예제는 원소 타입을 따로 검사하지 않는다. |
| 사후 조건 | 반환값은 `value > 0`을 만족하는 위치 수이며 `0 <= 결과 <= len(values)`다. |
| 부수 효과 | 함수는 입력 순서를 포함해 리스트의 내용을 그대로 유지한다. |

반환값의 범위만 확인하면 항상 0을 반환하는 구현도 통과한다. 입력의 조건, 정확한 계산 결과, 변경 여부를 각각 정하면 어떤 검사가 필요한지도 드러난다.

!!! warning "흔한 오해"
    집합으로 변환해 중복을 없애면 세는 단위가 위치에서 서로 다른 값으로 바뀐다. `[2, 2]`의 결과는 2다.

## 이론 2. 반복 불변식으로 정당성 설명하기

반복 불변식(loop invariant)은 반복의 기준 지점마다 성립하는 조건이다. 여기서 그 지점은 다음 원소를 처리하기 직전이다. 개념상 이미 읽은 원소 수를 `i`라고 두면 불변식은 **count가 접두 구간 [0, i)의 양수 개수다**이다. 코드는 `for`로 순회하므로 `i`를 따로 저장할 필요가 없다.

~~~text
처리한 구간       다음 값   처리 후 count
[0, 0)              3           1
[0, 1)              0           1
[0, 2)             -2           1
[0, 3)              5           2
[0, 4)              끝          2
~~~

1. 초기화. `i = 0`일 때 구간이 비어 있으므로 `count = 0`이 맞다.
2. 유지. 현재 값이 양수이면 하나를 더한다. 그 외에는 그대로 둔다. 구간을 `[0, i + 1)`로 넓혀도 조건이 성립한다.
3. 종료. 남은 원소 수 `n - i`가 반복마다 1씩 줄어 0이 된다. 이제 `i = n`이므로 불변식이 전체 리스트의 양수 개수를 보장한다.

원소 수를 `n`이라 두면 비교는 입력 내용과 관계없이 정확히 `n`회다. 비교와 카운터 갱신을 상수 비용으로 세는 모델에서 시간은 `Θ(n)`, 보조 공간은 원소 참조와 카운터를 포함한 상수 개의 변수이므로 `Θ(1)`이다.

!!! warning "흔한 오해"
    불변식이 유지되는 것과 반복이 끝나는 것은 각각 설명해야 한다. 이 예제에서는 남은 길이가 줄어드는 성질이 종료를 보장한다.

## 이론 3. 경계에서 무엇을 확인할까

| 입력 | 기대값 | 드러나는 실수 |
|---|---:|---|
| `[]` | 0 | 초기값을 잘못 정하거나 첫 원소를 무조건 읽는다. |
| `[0]` | 0 | `>`를 `>=`로 쓴다. |
| `[-1, 4]` | 1 | 마지막 원소를 건너뛴다. |
| `[2, 2]` | 2 | 같은 값의 다른 위치를 빼먹는다. |

| 언어 | 같은 계약을 표현하는 방법 |
|---|---|
| Python | 정수 리스트를 읽고 정수 개수를 반환한다. 별도 경계가 필요한 실습에서는 음수 인덱스가 유효한 Python과 계약을 구분한다. |
| C17 | `const int *values, size_t n`을 받아 `size_t`로 센다. 전달한 길이만큼 유효한 원소가 있어야 하며, 빈 입력에서는 원소를 역참조하지 않는다. |
| C++20 | `std::span<const int>`에 포인터와 길이를 함께 담고 범위 기반 `for`로 읽을 수 있다. |
| Rust | `&[i32]` 슬라이스를 빌리고 `usize`로 센다. 불변 빌림으로 이 함수의 원소 수정을 막는다. |

!!! warning "흔한 오해"
    서로 다른 결과를 만드는 경계 테스트는 구현 오류를 찾는 데 도움을 준다. 유한한 테스트의 통과만으로 모든 입력에 대한 정당성이 증명되지는 않는다.

## 예시 따라가기

저장소 루트에서 실행한다. Python이 없다면 [설치 안내](https://docs.python.org/3/using/index.html)를 참고하고 `python3 --version`으로 확인한다. `[]`에서 반복이 한 번도 돌지 않을 때도 출력이 나오는지 본다.

```bash
python3 examples/algorithms/specifications-invariants-and-boundary-tests/demo.py
```

```python
--8<-- "examples/algorithms/specifications-invariants-and-boundary-tests/demo.py"
```

```text
--8<-- "examples/algorithms/specifications-invariants-and-boundary-tests/demo.expected"
```

## 직접 해 보기

1. 정수 `stop`을 받는 `count_positive_prefix`를 완성한다. 인덱스 `[0, stop)`의 양수만 세고 `stop`이 0보다 작거나 길이보다 크면 `ValueError`를 일으킨다.
2. `first_nonpositive`는 0 이하인 원소의 첫 인덱스를 반환한다. 빈 입력을 포함해 해당 원소가 없으면 `None`을 반환한다.
3. `positive_prefix_length`는 맨 앞에서부터 끊기지 않고 이어지는 양수의 개수를 반환한다. 첫 값이 0 이하이면 0이다.

```python
--8<-- "examples/algorithms/specifications-invariants-and-boundary-tests/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. `stop`이 유효하면 `range(stop)`의 마지막 인덱스는 `stop - 1`이다. `stop = 0`에서는 원소를 전혀 읽지 않는다.
    2. `enumerate`는 각 원소와 0부터 시작하는 인덱스를 함께 준다. 가장 작은 인덱스부터 검사하므로 첫 성공에서 반환할 수 있다.
    3. 처음 양수가 아닌 위치가 `i`이면 앞에 양수가 `i`개 있다. `None`은 모든 원소가 양수인 경우이므로 길이를 반환한다.

    ```python
    --8<-- "examples/algorithms/specifications-invariants-and-boundary-tests/practice_solution.py"
    ```

    ```text
    --8<-- "examples/algorithms/specifications-invariants-and-boundary-tests/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 자료구조 복습 · 입력 길이가 n이면 기본 연산을 어떻게 세는가?"
    이 함수의 `value > 0`을 생각한다.

    ??? success "정답과 해설"
        **정확히 n회**다. 각 원소를 한 번씩 검사하고 중간에 멈추지 않는다.

??? question "Q2. [3, 0, -2, 5]에서 앞의 두 값만 읽었을 때 count는?"
    접두 구간의 끝은 포함하지 않는다.

    ??? success "정답과 해설"
        **1**이다. `[0, 2)`에서 3만 비교 조건을 만족한다.

??? question "Q3. 빈 입력에서 왜 결과가 0인가?"
    초기화 값과 반복 횟수를 답한다.

    ??? success "정답과 해설"
        **초기값 0으로 바로 반환**한다. 빈 리스트에서 반복 본문을 실행하지 않는다.

??? question "Q4. 비교를 >=로 바꾼 오류는 어떤 입력에서 가장 짧게 드러나는가?"
    A) `[]`  B) `[1]`  C) `[0]`  D) `[-1]`

    ??? success "정답과 해설"
        **C**. `[0]`은 명세상 0을 반환해야 하는데 바꾼 구현은 1을 반환한다.

??? question "Q5. first_nonpositive([0, 3])의 결과를 if result로 검사해도 되는가?"
    찾은 첫 위치가 0이라는 점을 확인한다.

    ??? success "정답과 해설"
        **`result is None`으로 구분한다.** 인덱스 0도 거짓으로 평가되므로 진리값 검사로는 누락 여부와 분리할 수 없다.

실행으로 확인할 수 있는 답과 추가 경계는 저장소 루트에서 `python3 examples/algorithms/specifications-invariants-and-boundary-tests/quiz_check.py`로 검사한다.

## 한 장 요약

- 입력의 전제와 반환값의 사후 조건을 먼저 적는다.
- 읽은 접두 구간의 결과가 누적 변수에 들어 있다는 조건을 초기화하고 유지한다.
- 남은 길이가 0이 되면 접두 구간이 전체 입력과 같아진다.
- 빈 입력·첫 위치·끝 위치·중복을 각각 실행해 본다.

[알고리즘 학습 경로](index.md) · [02강 선형 탐색과 이진 탐색](linear-and-binary-search.md)

## 더 읽기

- [MIT OpenCourseWare · 알고리즘과 정확성](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/resources/lecture-1-algorithms-and-computation/)
- [WG14 N2310 · C17과의 변경 표시 초안, 배열 인자와 반복문](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n2310.pdf)
- [C++20 작업 초안 N4861 · span](https://timsong-cpp.github.io/cppwp/n4861/views.span)
- [Rust 표준 라이브러리 · 슬라이스](https://doc.rust-lang.org/std/primitive.slice.html)
