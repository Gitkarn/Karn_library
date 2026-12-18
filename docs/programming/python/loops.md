# 04. 반복문

!!! abstract "이 강의의 핵심 한 줄"
    같은 일을 여러 번 시킬 때는 `for`로 횟수나 항목을 따라 돌고, 끝나는 때를 조건으로만 알 수 있으면 `while`을 쓴다. 반복 안에서 값을 쌓아 가는 것이 가장 흔한 쓰임이다.

예상 소요 30분 · 선행 지식 01~03강 · 확인한 버전 Python 3.12, 3.13, 3.14

## 이번 강의의 목표

- `range`와 `for`로 반복 횟수와 반복 변수의 값을 예측한다.
- `while`의 끝나는 조건을 세우고 `break`와 `continue`가 하는 일을 구분한다.
- 합·개수처럼 값을 쌓아 가는 누적 패턴을 쓰고 흔한 실수를 찾는다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
for i in range(3):
    print(i)
```

몇 줄이 출력되고 마지막 줄은 무엇일까요? 이론 1에서 확인하세요.

## 이론 1. for와 range

**반복문**은 들여쓴 블록을 여러 번 실행합니다. `for 이름 in 대상:`은 대상에서 항목을 하나씩 꺼내 **반복 변수** 이름에 붙이고 블록을 한 번씩 실행합니다. 이 강의에서 대상은 문자열(글자를 하나씩)과 `range`입니다.

`range`는 정수의 나열을 만듭니다. `range(n)`은 `0`부터 `n - 1`까지(n이 0 이상이면 n개)이고, `range(a, b)`는 `a`부터 `b - 1`까지, `range(a, b, step)`은 `step`씩 건너뜁니다. 슬라이스처럼 **끝(stop)은 포함하지 않습니다**. 그래서 `range(1, 6)`은 `1, 2, 3, 4, 5`이고, 예측 문제는 `0`, `1`, `2` 세 줄입니다.

반복 변수는 한 번이라도 돌았다면 반복이 끝난 뒤에도 마지막으로 대입된 값으로 남아 있습니다(위 예에서 `i`는 `2`). 블록 안에서 반복 변수에 다시 대입해도 이름표만 옮겨질 뿐 다음 반복에는 영향이 없습니다. 다음 반복은 `range`가 정한 다음 값을 새로 붙입니다.

!!! warning "흔한 오해"
    `range(1, 5)`가 5까지라고 생각하기 쉽습니다. 끝은 포함하지 않아 `1, 2, 3, 4`이므로, 1부터 n까지가 필요하면 `range(1, n + 1)`로 씁니다. 이것이 반복문에서 가장 흔한 "하나 모자람/넘침" 실수입니다.

## 이론 2. while, break, continue

`while 조건:`은 블록을 실행하기 **전에** 조건을 검사하고, 참인 동안 반복합니다. 거짓이 되면 반복문 다음 줄로 넘어갑니다. 처음부터 거짓이면 한 번도 실행하지 않습니다. 몇 번 돌지 미리 모르고 조건으로만 알 수 있을 때 `while`을 씁니다. `for`는 대상의 항목이 끝나면 저절로 멈춥니다. `while`은 조건이 거짓이 되면 끝나고 `break`로도 끝낼 수 있습니다. 카운트다운처럼 조건을 거짓으로 만들어 끝낼 때는 조건의 값을 블록 안에서 바꿉니다.

두 문장이 반복 흐름을 바꿉니다. `break`는 **반복문 전체**를 즉시 끝내고, `continue`는 **이번 반복의 나머지**만 건너뛰고 다음 반복으로 갑니다. 둘은 보통 `if` 안에 씁니다. 무한히 도는 `while True:`에서 `break`로 빠져나오는 모양도 흔합니다.

```python
while True:
    answer = input("종료하려면 q: ")
    if answer == "q":
        break
```

!!! warning "흔한 오해"
    `break`가 `if` 블록만 끝낸다고 생각하기 쉽습니다. `break`는 `if`가 아니라 가장 가까운 반복문을 끝냅니다. 또 `while n > 0:`을 쓰고 `break`도 없이 블록 안에서 `n`을 줄이지 않으면 조건이 영원히 참이라 프로그램이 끝나지 않습니다(터미널에서는 `Ctrl+C`로 멈춥니다).

## 이론 3. 누적 패턴과 흔한 실수

반복의 가장 흔한 쓰임은 **누적**입니다. 쌓을 이름을 반복 **밖에서** 시작값으로 만들고, 반복 **안에서** 갱신합니다. `total += k`는 숫자에서 `total = total + k`의 줄임이고(리스트는 다름) `-=`, `*=`, `//=`도 같은 꼴입니다.

| 목적 | 시작값 | 반복 안의 갱신 |
|---|---|---|
| 합 | `total = 0` | `total += k` |
| 개수 | `count = 0` | 조건이 맞을 때 `count += 1` |
| 최댓값 | `best = 처음 값` | `if v > best: best = v` |
| 글자 모으기 | `result = ""` | `result += ch` |

문자열은 불변이므로 `result += ch`는 글자를 덧붙이는 것이 아니라 이어 붙인 새 문자열에 이름을 다시 붙이는 일입니다. 단어 세기처럼 "지금 단어 안인가" 같은 상태를 `True`/`False` 이름에 기억해 두고 반복마다 갱신하는 방법도 누적의 한 종류입니다.

흔한 실수는 세 가지입니다. 첫째 끝 값을 포함하지 않는 off-by-one, 둘째 시작값을 반복 **안에서** 다시 `0`으로 만들어 누적이 매번 지워지는 것, 셋째 조건이 계속 참이고 `break`에도 닿지 못하는 무한 반복입니다.

!!! warning "흔한 오해"
    `total = 0`을 반복 안에 쓰면 합이 쌓일 것 같지만, 매 반복의 첫 줄에서 0으로 돌아가 마지막 값만 남습니다. 시작값은 반드시 반복 밖에 둡니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python/loops/demo.py
```

입력을 물으면 `파이썬은`과 `재미있다` 사이에 공백 세 칸, 앞에 공백 두 칸을 둔 문장을 칩니다.

```python
--8<-- "examples/python/loops/demo.py"
```

`demo.stdin`의 문장을 입력했을 때의 실행 결과입니다.

```text
--8<-- "examples/python/loops/demo.expected"
```

확인할 것: `range(2, 11, 4)`는 `2, 6, 10`이고 반복 뒤에도 `i`는 `10`, 누적한 `total`은 `18`입니다. 단어 세기는 공백이 아닌 글자 중 "단어가 새로 시작되는 글자"만 셉니다. `while`은 1000이 2000, 4000, 8000이 되는 3번 만에 5000을 넘습니다. 짝수는 `continue`로 건너뛰고 `n > 7`에서 `break`로 반복 전체를 끝내 `1`, `3`, `5`, `7`만 나옵니다.

## 직접 해 보기

**자릿수 합 계산기**를 완성해 봅니다. 12345의 자릿수 합은 1+2+3+4+5입니다. 입력은 양의 정수라고 가정합니다. 01강의 `%`와 `//`를 씁니다. `n % 10`은 마지막 자리이고 `n // 10`은 마지막 자리를 버린 수입니다. 뼈대의 `TODO`를 채우세요.

```python
--8<-- "examples/python/loops/practice_starter.py"
```

1. `while`로 마지막 자리를 `digit_sum`에 더하고 `n`을 줄입니다. 목표 출력은 `12345의 자릿수 합: 15`입니다.
2. `str(number)`의 글자를 `for`로 돌며 `int(ch)`를 더하는 방법으로도 구해 같은 값이 나오는지 확인합니다.
3. 도전 1: 자릿수가 몇 개인지 세어 출력합니다.
4. 도전 2: `n //= 10` 줄을 빼면 어떻게 될지 먼저 예측합니다(실행하지 마세요).

??? success "예시 답안"
    ```python
    --8<-- "examples/python/loops/practice_solution.py"
    ```

    입력 `12345`를 줬을 때의 출력입니다. 도전 2의 답은 "끝나지 않는다"입니다. `n`이 줄지 않아 `n > 0`이 계속 참입니다.

    ```text
    --8<-- "examples/python/loops/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 3강 복습: `5 > 3 > 1`의 결과는?"
    A) `True`  B) `False`  C) `TypeError`  D) `3`

    ??? success "정답과 해설"
        **A**. 이어 쓴 비교는 `5 > 3 and 3 > 1`과 같아 `True`입니다.

??? question "Q2. `for i in range(2, 8, 3): print(i)`가 출력하는 값은?"
    A) `2 5 8`  B) `2 5`  C) `2 3 4 5 6 7`  D) `5 8`

    ??? success "정답과 해설"
        **B**. 2에서 시작해 3씩 건너뛰어 2, 5이고, 다음 값 8은 끝(8)과 같아 포함되지 않습니다.

??? question "Q3. 아래 코드가 출력하는 값은?"
    ```python
    total = 0
    for k in range(1, 6):
        if k == 3:
            continue
        total += k
    print(total)
    ```

    ??? success "정답과 해설"
        **12**. `k`가 3일 때만 더하기를 건너뛰므로 1+2+4+5입니다. `break`였다면 `total`은 3이었을 것입니다.

??? question "Q4. `n = 5`로 시작한 `while n > 0:` 블록이 `print(n)`만 한다면 어떻게 될까요? 고치는 방법도 말해 보세요."
    ??? success "정답과 해설"
        끝나지 않습니다. `n`이 변하지 않아 조건이 계속 참이기 때문입니다. 블록 안에 `n -= 1`을 넣어 조건이 언젠가 거짓이 되게 합니다.

??? question "Q5. `range(1, n)`으로 1부터 n까지의 합을 구하면 틀리는 이유를 한 문장으로 설명해 보세요."
    ??? success "정답과 해설"
        `range`의 끝 값은 포함되지 않아 n이 더해지지 않기 때문입니다. `range(1, n + 1)`로 씁니다(n이 5면 10이 아니라 15).

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `for 이름 in 대상:`은 항목을 하나씩 꺼내 블록을 실행한다.
    2. `range(a, b, step)`은 끝을 포함하지 않는다. `range(n)`은 `0`부터 `n - 1`까지다.
    3. `while`은 조건이 참인 동안 반복하고 거짓이 되거나 `break`를 만나면 끝난다. 값을 줄여 끝내는 식이면 블록 안에서 갱신한다.
    4. `break`는 반복문 전체를, `continue`는 이번 반복의 나머지를 끝낸다.
    5. 누적은 시작값을 반복 밖에서 만들고 반복 안에서 `+=` 등으로 갱신한다.

!!! failure "가장 흔한 실수 3가지"
    - `range(1, n)`처럼 끝 값이 포함된다고 착각한다.
    - 누적 변수의 시작값을 반복 안에서 다시 만든다.
    - 조건이 계속 참이고 `break`에도 닿지 못해 `while`이 무한 반복에 빠진다.

다음 강의: **05. 리스트와 튜플**

## 더 읽기

- [Python 공식 튜토리얼: for 문](https://docs.python.org/3/tutorial/controlflow.html#for-statements)
- [Python 공식 튜토리얼: range() 함수](https://docs.python.org/3/tutorial/controlflow.html#the-range-function)
- [Python 공식 튜토리얼: break와 continue](https://docs.python.org/3/tutorial/controlflow.html#break-and-continue-statements-and-else-clauses-on-loops)
- [Python 언어 레퍼런스: while 문](https://docs.python.org/3/reference/compound_stmts.html#the-while-statement)
