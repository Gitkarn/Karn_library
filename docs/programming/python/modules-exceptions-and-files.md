# 08. 모듈, 예외, 텍스트 파일

!!! abstract "이 강의의 핵심 한 줄"
    `import`로 표준 라이브러리의 모듈을 쓰고, `try`/`except`로 예상되는 예외를 종류별로 처리하며, `with open()`으로 텍스트 파일을 읽고 쓴다. `with`는 블록이 끝나면 파일을 닫는다.

예상 소요 40분 · 선행 지식 01~07강 · 확인한 버전 Python 3.12, 3.13, 3.14

## 이번 강의의 목표

- `import`와 `from ... import`로 `math`, `random`, `pathlib`을 쓰고 시드 고정의 뜻을 설명한다.
- `try`/`except`/`else`/`finally`의 실행 순서를 예측하고 예외 종류를 가른다.
- `with open()`으로 텍스트를 쓰고 읽으며 임시 폴더에서 안전하게 연습한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
try:
    n = int("12a")
except ValueError:
    print("A")
else:
    print("B")
finally:
    print("C")
```

무엇이 출력될까요? 이론 2에서 확인하세요.

## 이론 1. 모듈과 import

**모듈**은 함수와 값을 모아 둔 단위(보통 파일 하나)이고, **표준 라이브러리**는 파이썬과 함께 오는 모듈 모음이라 설치 없이 쓸 수 있습니다. `import math`는 모듈 객체를 이름 `math`에 붙이고(01강의 이름표) `math.sqrt(16)`처럼 `모듈.이름`으로 꺼내 씁니다. `from math import sqrt`는 `sqrt`라는 이름만 붙입니다. 없는 모듈은 `ModuleNotFoundError`입니다.

- `math`: `sqrt`(항상 `float`, `math.sqrt(16)`은 `4.0`), `floor`(내림)와 `ceil`(올림)은 `int`를 돌려주고 `isclose(a, b)`는 소수 오차를 허용해 비교합니다(01강의 `0.1 + 0.2 == 0.3`은 `False`).
- `random`: 난수를 줍니다. `randint(1, 6)`은 1과 6을 포함한 정수이고 `choice(리스트)`는 항목 하나를 고릅니다. `random.seed(7)`로 시작점(**시드**)을 고정하면 같은 파이썬에서 같은 코드가 같은 수열을 다시 만듭니다. 호환 시더·같은 시드면 `random()`만 버전이 달라도 같고 나머지는 바뀔 수 있어 이 강의는 값 대신 재현되는지만 확인합니다.
- `pathlib`: 경로를 객체로 다룹니다. `Path(폴더) / "memo.txt"`의 `/`는 경로를 잇고, `.name`, `.suffix`, `.exists()`, `.read_text(encoding="utf-8")`가 있습니다.

!!! warning "흔한 오해"
    `import math` 뒤에 `sqrt(16)`만 써도 된다고 생각하기 쉽습니다. 붙은 이름은 `math`뿐이라 `NameError`입니다. `math.sqrt(16)`이나 `from math import sqrt`로 씁니다.

## 이론 2. 예외와 try/except

**예외**는 실행 중 문제가 생기면 일어나는 신호이고, 잡지 않으면 프로그램이 멈추고 오류가 출력됩니다. 종류 이름으로 구분합니다: `ValueError`(`int("abc")`), `TypeError`(`1 + "a"`), `ZeroDivisionError`(`1 / 0`), `IndexError`(`[1][5]`), `KeyError`(`{}["k"]`), `AttributeError`(`"a".nope()`), `NameError`, `FileNotFoundError`(없는 파일 열기). 메시지 문구는 버전마다 달라질 수 있으니 종류로 판단합니다.

`try:` 안에서 예외가 나면 그 자리에서 멈추고 위에서부터 처음 맞는 `except 종류:` **하나만** 실행합니다(`except (A, B) as e:`는 여러 종류와 예외 객체). `else`는 `try`가 예외 없이 끝까지 실행됐을 때만 실행됩니다. `finally`는 `try`에 들어간 뒤 정상 종료·예외·`return` 어느 쪽이든 실행됩니다. 그 코드가 정상으로 끝나면 원래의 `return` 값이나 잡히지 않은 예외가 이어지고, 안의 `return`이나 새 예외는 원래 결과를 덮어씁니다(`finally` 안의 `return`은 3.14에서 `SyntaxWarning`이니 피합니다). 예측 문제의 답은 `A`, `C`입니다. 함수 안에서 잡히지 않은 예외는 호출한 쪽으로 전달되고, 직접 일으킬 땐 `raise ValueError("설명")`입니다. `else` 안의 예외는 같은 `try`의 `except`가 못 잡습니다.

!!! warning "흔한 오해"
    `except:`로 모두 삼키면 안전하다고 생각하기 쉽습니다. 철자 오류 같은 버그(`NameError`)를 숨기고 Ctrl+C(`KeyboardInterrupt`)까지 잡아 멈추지 못하게 합니다. 기대하는 종류만 잡고 `try`에는 예외가 날 줄만 넣습니다.

## 이론 3. 텍스트 파일과 with

`open(경로, 모드, encoding="utf-8")`은 파일 객체를 돌려줍니다. 모드는 `"r"`(읽기, 생략하면 이것), `"w"`(쓰기: 있으면 내용을 지우고 새로 시작, 없으면 만듦), `"a"`(끝에 덧붙이기)입니다. 인코딩 기본값은 환경에 따라 다를 수 있어 `encoding="utf-8"`을 적습니다. `f.write(문자열)`은 줄바꿈을 붙이지 않으니 `"\n"`을 직접 씁니다. `for line in f:`는 한 줄씩 돌고 줄 끝의 `"\n"`을 포함하며(`removesuffix("\n")`으로 뺌, 마지막 줄은 없을 수 있음), `f.read()`는 남은 전체를 문자열로 줍니다. 이미 끝까지 읽었다면 `""`입니다.

`with open(...) as f:`는 블록이 끝나면(예외로 나가도) 파일을 닫습니다(`f.closed`가 `True`). 연습용 파일은 `tempfile.TemporaryDirectory()`를 `with`로 열어 **임시 폴더**에만 만듭니다. 블록이 끝나면 폴더가 지워지고 경로는 실행마다 달라 출력하지 않습니다.

!!! warning "흔한 오해"
    `"w"`로 열면 이어 쓴다고 생각하기 쉽습니다. 기존 내용이 지워지고 새로 시작합니다. 덧붙이려면 `"a"`입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python/modules-exceptions-and-files/demo.py
```

```python
--8<-- "examples/python/modules-exceptions-and-files/demo.py"
```

```text
--8<-- "examples/python/modules-exceptions-and-files/demo.expected"
```

확인할 것: `divide(6, 3)`은 `else`, `divide(1, 0)`은 `except`가 실행되고 둘 다 `finally`를 거칩니다. 마지막 `False`는 임시 폴더가 지워졌다는 뜻입니다.

## 직접 해 보기

**점수 기록 정리**를 완성해 봅니다. 일부러 깨진 줄이 섞여 있습니다. `line.split()`은 공백을 기준으로 나눈 리스트를 돌려줍니다(`"민 80".split()`은 `['민', '80']`). 뼈대의 `TODO`를 채우세요.

```python
--8<-- "examples/python/modules-exceptions-and-files/practice_starter.py"
```

1. 임시 폴더의 파일에 `lines`를 한 줄씩 씁니다.
2. 읽으며 `ValueError`가 나는 줄은 세고, 성공한 줄의 점수는 `else`에서 모읍니다.
3. 점수 목록과 깨진 줄 수, 평균의 내림과 올림을 출력합니다.
4. 도전: 임시 폴더가 지워진 뒤 `path`를 읽으면 어떤 예외가 날지 예측하고 `finally`까지 써서 처리합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/python/modules-exceptions-and-files/practice_solution.py"
    ```

    출력입니다. `"수 abc"`는 `int` 변환에서, `"호"`는 `split` 결과가 하나라 언패킹에서 `ValueError`입니다. 도전의 답은 `FileNotFoundError`입니다.

    ```text
    --8<-- "examples/python/modules-exceptions-and-files/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 7강 복습: `def add(a, b=1): return a + b`일 때 `add(2)`는?"
    A) `3`  B) `2`  C) `None`  D) `TypeError`

    ??? success "정답과 해설"
        **A**. `b`를 생략하면 기본값 1이 쓰여 `2 + 1`입니다.

??? question "Q2. `try`가 예외 없이 끝까지 실행되면 `else`와 `finally`는 실행될까요? 예외를 `except`가 처리하면요?"
    ??? success "정답과 해설"
        `try`가 예외 없이 끝까지 실행되면 둘 다 실행되고(`else`가 먼저), 예외를 처리했다면 `else`는 건너뛰고 `finally`만 실행됩니다.

??? question "Q3. `memo.txt`에 `가`가 한 줄 들어 있을 때 `open(path, 'w', encoding='utf-8')`로 `나`를 쓰면 파일 내용은?"
    A) `가`와 `나` 두 줄  B) `나`만  C) `가`만  D) 오류

    ??? success "정답과 해설"
        **B**. `"w"`는 기존 내용을 지우고 새로 씁니다. 두 줄로 만들려면 `"a"`로 엽니다.

??? question "Q4. `int('3.5')`, `[1, 2][2]`, `{}['k']`가 일으키는 예외는 차례로?"
    A) `ValueError`, `IndexError`, `KeyError`  B) `TypeError`, `IndexError`, `NameError`  C) `ValueError`, `KeyError`, `IndexError`  D) 모두 `ValueError`

    ??? success "정답과 해설"
        **A**. 정수 모양이 아닌 글자(`'3.5'` 포함)는 `ValueError`, 없는 번호는 `IndexError`, 없는 키는 `KeyError`입니다.

??? question "Q5. 파일을 `open`만 하지 않고 `with open(...) as f:`로 여는 이유를 한 문장으로 말해 보세요."
    ??? success "정답과 해설"
        블록이 끝나면, 예외가 나도 파일이 자동으로 닫히기 때문입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `import 모듈`은 모듈 객체를 이름에 붙여 `모듈.이름`으로 쓰고, `from 모듈 import 이름`은 그 이름만 붙인다.
    2. `random.seed`로 시드를 고정하면 같은 파이썬에서 같은 수열이 재현되지만 버전 간 값은 `random()`만 약속된다.
    3. 예외가 나면 맞는 첫 `except`만, 예외 없이 끝까지 실행됐을 때만 `else`가, 어느 쪽이든 `finally`가 실행된다.
    4. 예외는 종류 이름으로 구분하고 기대하는 종류만 잡는다.
    5. `"w"`는 지우고 쓰기, `"a"`는 덧붙이기이고 `with`가 끝나면 파일이 닫힌다. 연습 파일은 임시 폴더에 만든다.

!!! failure "가장 흔한 실수 3가지"
    - `import math` 뒤에 `sqrt(...)`만 써서 `NameError`가 난다.
    - `"w"`로 열어 기존 내용을 날린다.
    - `except:`로 모든 오류를 삼켜 버그를 숨긴다.

[Python 중급](../python-intermediate/index.md) · [데이터 입문](../data-science/index.md)

## 더 읽기

- [Python 공식 튜토리얼: 오류와 예외](https://docs.python.org/3/tutorial/errors.html)
- [Python 공식 튜토리얼: 파일 읽고 쓰기](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)
- [Python 공식 문서: pathlib](https://docs.python.org/3/library/pathlib.html)
