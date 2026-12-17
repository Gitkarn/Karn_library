# 07. 함수

!!! abstract "이 강의의 핵심 한 줄"
    함수(`def`)는 이름 붙인 코드 묶음이다. 호출하면 매개변수 이름이 인자로 넘긴 객체를 가리키고, `return`한 값(없으면 `None`)이 호출 자리의 값이 된다.

예상 소요 35분 · 선행 지식 01~06강 · 확인한 버전 Python 3.12, 3.13, 3.14

## 이번 강의의 목표

- `def`로 함수를 만들어 위치·키워드 인자와 기본값으로 부르고 반환값(없으면 `None`)을 설명한다.
- 인자가 같은 객체를 가리킨다는 규칙으로 호출한 쪽의 리스트가 바뀌는 경우와 안 바뀌는 경우를 가른다.
- 지역·전역·내장 이름의 찾는 순서를 설명하고 `key=`에 함수나 `lambda`로 정렬한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def f(items):
    items.append(1)
    return len(items)

nums = [5]
print(f(nums), nums)
```

무엇이 출력될까요? 이론 2에서 확인하세요.

## 이론 1. 함수 정의와 반환값

**함수**는 이름 붙인 코드 묶음입니다. `def 이름(매개변수):`와 들여쓴 본문으로 만듭니다. `def`가 실행돼야 함수 객체가 이름에 붙으므로(01강) 호출보다 먼저 실행돼야 하고, 본문은 `이름(인자)`로 **호출**할 때 실행됩니다. 정의에 적는 이름은 **매개변수**, 호출 때 넘기는 값은 **인자**입니다.

`return 값`을 실행하면 그 자리에서 함수가 끝나고 그 값이 호출 식의 값이 됩니다(`finally`와 함께는 08강). `return`을 만나지 않고 끝나거나 값 없이 `return`만 쓰면 `None`을 돌려줍니다. `return 값1, 값2`는 튜플 하나라 05강의 언패킹으로 받습니다.

!!! warning "흔한 오해"
    `print`가 값을 돌려준다고 생각하기 쉽습니다. 화면에 보여 줄 뿐이라 `result = show("hi")`는 `None`이니 값을 쓰려면 `return`합니다.

## 이론 2. 인자 넘기기

호출 인자는 두 가지입니다. **위치 인자**는 순서대로 짝지어지고(`area(3, 4)`), **키워드 인자**는 `이름=값`으로 순서와 무관합니다(`area(height=5, width=2)`). 섞어 쓸 때 키워드 인자 뒤에 위치 인자를 직접 적으면 `SyntaxError`입니다. **기본값**(`def area(width, height=1)`)이 있으면 인자를 생략할 수 있고, 이 강의의 매개변수는 기본값 있는 것 뒤에 없는 것을 둘 수 없습니다(`SyntaxError`). 인자가 맞지 않으면 `TypeError`입니다. 기본값은 `def`가 실행될 때 한 번만 만들어지므로 `items=[]`처럼 가변 기본값은 호출마다 같은 리스트를 공유합니다. `items=None`으로 받고 안에서 `[]`를 만듭니다.

호출하면 매개변수 이름이 인자로 넘긴 **객체를 가리킵니다**(`=`와 같고 복사 안 함). "값으로 전달"이나 "참조로 전달"로 외우기보다 같은 객체를 가리킨다(객체 공유 호출)고 이해합니다. 예측 문제의 답은 `2 [5, 1]`입니다. `append`는 객체를 바꾸므로 호출한 쪽의 `nums`에도 보입니다. 반면 매개변수에 `=`로 새 객체를 붙이면(`items = items + [1]`) 그 이름만 옮겨 가고 호출한 쪽은 그대로입니다. 정수와 문자열은 불변이라 함수 안에서 바꿀 방법이 없습니다. 단 리스트의 `a += [1]`은 `a = a + [1]`과 달리 제자리 변경이라 호출한 쪽에도 보입니다.

!!! warning "흔한 오해"
    매개변수에 값을 대입하면 호출한 쪽 변수가 바뀐다고 생각하기 쉽습니다. 대입은 함수 안의 이름만 옮기고, 호출한 쪽에 보이는 것은 `append` 같은 변경뿐입니다.

## 이론 3. 이름의 범위

함수 안에서 이름은 **지역 → 전역 → 내장** 순서로 찾습니다(함수 안의 함수는 다루지 않습니다). **지역 이름**은 매개변수와 함수 안에서 대입한 이름(`+=`, `for` 변수 포함)이고 함수가 끝나면 쓸 수 없습니다(밖에서 쓰면 `NameError`). **전역 이름**은 함수 밖에서 만든 이름으로 함수 안에서 읽을 수 있습니다. **내장 이름**은 `print`, `len`, `sorted`처럼 처음부터 있는 이름입니다.

함수 안에 이름에 대한 대입이 있으면 `global` 선언이 없는 한 그 이름은 함수 전체에서 지역 이름이라 대입 전에 읽으면 `UnboundLocalError`(`NameError`의 한 종류)입니다. `global 이름`을 선언하면 대입이 전역 이름에 닿지만 인자와 `return`이 안전합니다. 전역 리스트에 `append`하는 것은 대입이 아니라 변경이라 지역 이름을 만들지 않습니다.

!!! warning "흔한 오해"
    함수 안의 `x = 2`가 바깥의 `x`를 바꾼다고 생각하기 쉽습니다. `global`이 없으면 새 지역 이름일 뿐 바깥 `x`는 그대로입니다.

## 이론 4. docstring과 함수를 값처럼

**docstring**은 본문 첫 문장인 문자열 리터럴(`"""설명"""`)로 `area.__doc__`나 `help(area)`로 읽습니다. 함수도 객체라 `f = area`로 이름을 더 붙이거나 인자로 넘길 수 있습니다. `sorted(words, key=len)`은 항목마다 `len`을 한 번씩 불러 그 결과로 정렬하고, 같으면 원래 순서를 지킵니다. `min`, `max`도 `key=`를 받습니다. `len`처럼 **괄호 없이 함수 자체**를 넘깁니다.

**lambda**는 `lambda 매개변수: 식`으로 쓰는 이름 없는 함수로 식 하나의 값을 돌려줍니다(`return`을 쓰지 않음). `key=lambda w: w[-1]`은 마지막 글자 기준이고, 길어지면 `def`로 씁니다.

!!! warning "흔한 오해"
    `key`가 항목을 바꿔 돌려준다고 생각하기 쉽습니다. `sorted(words, key=len)`의 결과는 길이가 아니라 원래 단어이고 `key`는 순서의 기준일 뿐입니다. `key=len()`처럼 괄호를 붙이면 `TypeError`입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python/functions/demo.py
```

```python
--8<-- "examples/python/functions/demo.py"
```

```text
--8<-- "examples/python/functions/demo.expected"
```

확인할 것: `show`의 결과 `None`, `cart`는 `add_item`만 바꿉니다.

## 직접 해 보기

**할인 계산기**를 완성합니다. 뼈대의 `TODO` 네 곳을 채우세요.

```python
--8<-- "examples/python/functions/practice_starter.py"
```

1. `percent`%를 뺀 정수 가격을 돌려주는 `discounted`를 정의합니다.
2. 항목마다 `쌀: 10800원`처럼 출력하고 쌀만 `percent=20`으로 한 번 더 출력합니다.
3. 싼 순서의 이름 리스트를 출력합니다.
4. 가장 싼 항목의 이름을 돌려주는 `cheapest`를 만듭니다.
5. 도전: `print`만 하는 `show_total`의 결과를 변수에 받으면 무엇일지 예측합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/python/functions/practice_solution.py"
    ```

    출력입니다. 도전의 답은 마지막 줄 `None`입니다. `show_total`에 `return`이 없기 때문입니다.

    ```text
    --8<-- "examples/python/functions/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 6강 복습: `d = {'a': 1, 'b': 2}`일 때 `for x in d: print(x)`가 출력하는 것은?"
    A) `a`, `b`  B) `1`, `2`  C) `('a', 1)`, `('b', 2)`  D) 오류

    ??? success "정답과 해설"
        **A**. 키만 나옵니다. 값은 `d.values()`, 짝은 `d.items()`입니다.

??? question "Q2. `def f(x): x * 2` 다음에 `print(f(3))`을 실행하면 무엇이 출력될까요?"
    ??? success "정답과 해설"
        `None`. `return`을 만나지 않고 끝나 `None`입니다. 6을 받으려면 `return x * 2`입니다.

??? question "Q3. `def a(L): L.append(1)`과 `def b(L): L = L + [1]`이 있을 때 `nums = []; a(nums); b(nums)` 뒤 `nums`는?"
    A) `[]`  B) `[1]`  C) `[1, 1]`  D) `None`

    ??? success "정답과 해설"
        **B**. `a`의 `append`는 호출한 쪽과 같은 리스트를 바꾸고, `b`의 대입은 `L`만 새 리스트로 옮깁니다.

??? question "Q4. 전역에 `count = 0`이 있을 때 `def inc(): count += 1`을 부르면 `UnboundLocalError`가 나는 이유는?"
    ??? success "정답과 해설"
        함수 안에 `count`에 대한 대입(`+=`)이 있어 `count`가 지역 이름이 되고, 값이 정해지기 전에 읽으려 하기 때문입니다.

??? question "Q5. `words = ['banana', 'fig', 'cherry', 'kiwi']`일 때 `sorted(words, key=len)`은?"
    A) `['fig', 'kiwi', 'banana', 'cherry']`  B) `[3, 4, 6, 6]`  C) `['banana', 'cherry', 'kiwi', 'fig']`  D) 오류

    ??? success "정답과 해설"
        **A**. 길이 3, 4, 6, 6 순이고 길이가 같은 `banana`와 `cherry`는 원래 순서입니다. 결과는 길이가 아니라 원래 단어입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `def`는 함수 객체를 만들어 이름에 붙이고 본문은 호출할 때 실행된다.
    2. `return`을 만나지 않고 끝나거나 값 없이 `return`만 쓰면 `None`을 돌려준다. `print`는 반환이 아니다.
    3. 키워드 인자 뒤에 위치 인자를 직접 적으면 `SyntaxError`이고, 기본값은 정의 때 한 번 만들어져 가변 기본값은 공유된다.
    4. 매개변수는 인자와 같은 객체를 가리킨다. 변경(`append`)은 호출한 쪽에 보이고 `=` 대입은 이름만 옮긴다.
    5. 이름은 지역, 전역, 내장 순으로 찾고 함수 안의 대입 이름은 `global`이 없으면 지역이다. `key=`에는 함수를 괄호 없이 넘긴다.

!!! failure "가장 흔한 실수 3가지"
    - 결과를 `print`만 하고 `return`하지 않아 `None`을 받는다.
    - 함수 안에서 전역 이름에 `+=`를 해서 `UnboundLocalError`가 나거나 `=`로 전역이 안 바뀐다.
    - `key=len()`처럼 괄호를 붙이거나 `[]` 기본값을 안에서 바꾼다.

다음 강의: **08. 모듈, 예외, 텍스트 파일**

## 더 읽기

- [Python 공식 튜토리얼: 함수 정의하기](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [Python 정렬 가이드](https://docs.python.org/3/howto/sorting.html)
