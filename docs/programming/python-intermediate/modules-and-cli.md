# 13. 모듈 경계와 명령줄 인터페이스

예상 소요 50분 · 선행 지식 중급 02·11·12강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    규칙 함수를 import로 재사용하고 인자 파싱과 프로세스 종료는 진입점에서 처리합니다.

## 이번 강의의 목표

- import와 직접 실행에서 __name__이 어떻게 달라지는지 설명한다.
- 위치 인자, 옵션, 변환 규칙을 ArgumentParser에 선언한다.
- 검사 함수, main(argv), 프로세스 진입점의 역할을 각각 검증한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
def main():
    print("검사 시작")

if __name__ == "__main__":
    main()
```

위 코드를 `demo.py`로 저장했습니다. 같은 폴더에서 `python3 -m demo`와 `python3 -c 'import demo'`를 각각 실행하면 어느 쪽에서 출력할까요?

## 이론 1. import 경계에 공개할 함수 정하기

앞의 코드는 `python3 -m demo`에서만 메시지를 출력합니다. 직접 `python3 demo.py`로 실행해도 최상위 실행 환경의 `__name__`은 `"__main__"`입니다. `import demo`에서는 모듈의 이름이 `"demo"`이므로 조건문 안의 호출을 건너뜁니다. `-m` 뒤에는 확장자 없는 모듈 이름을 쓰며, 그 모듈은 파이썬의 검색 경로에서 찾을 수 있어야 합니다.

가져오는 쪽은 `demo.is_too_wide("abcd", 3)`를 호출해 결과만 받을 수 있습니다. 이 함수는 문자열과 제한값을 받아 불리언을 반환합니다. 파일, 콘솔, 프로세스 인자에 접근하지 않아 다른 모듈이 같은 규칙을 쉽게 재사용합니다. 프로그램이 커지면 판단 함수들을 규칙 모듈에 모으고, CLI 모듈에서 그 규칙을 가져와 호출하는 방향으로 의존 관계를 유지할 수 있습니다.

!!! warning "흔한 오해"
    진입점 가드가 실행을 막는 범위는 들여쓰기한 블록뿐입니다. 모듈 최상위에 파일을 읽는 문장이 있으면 첫 import에서 실행될 수 있습니다.

## 이론 2. argparse에 인자 규칙 선언하기

`build_parser`에서 인자의 이름과 기본값을 정합니다. 위치 인자 `line`은 `nargs="?"`이므로 생략하면 기본값 `Hello`를 씁니다. `--max-width 4`는 옵션 문자열과 그 값이고, `parse_args`가 변환한 값은 `args.max_width`에 들어갑니다. 정수 기본값 `5`는 이미 원하는 타입이므로 그대로 사용합니다.

`type=positive_int`에 전달한 함수는 명령줄 문자열을 양의 정수로 바꿉니다. 숫자로 읽을 수 없거나 1 미만이면 `ArgumentTypeError`를 발생시킵니다. argparse가 사용법과 오류를 표준 오류에 쓰고 종료 상태 2로 끝냅니다. `--help`는 도움말을 표준 출력에 쓰고 상태 0으로 끝납니다. `allow_abbrev=False`를 사용했으므로 긴 옵션 이름을 짧은 접두사로 줄여 쓸 수 없습니다.

!!! warning "흔한 오해"
    `type=int`는 정수로 변환합니다. 양수 범위까지 제한하려면 변환 함수나 파싱 직후의 검사를 추가하세요.

## 이론 3. main과 실제 프로그램 종료 연결하기

`main(argv=None)`을 호출하면 `parse_args(None)`이 프로세스의 인자에서 실행 이름을 제외한 부분을 사용합니다. 호출자가 `main(["abcd", "--max-width", "4"])`처럼 목록을 주면 그 목록만 파싱합니다. 빈 목록 `[]`도 유효한 선택이며 이 프로그램에서는 두 인자 모두 기본값을 사용합니다.

파일 하단의 `raise SystemExit(main())`는 정상 경로에서 `main`이 반환한 정수를 프로세스 상태로 전달합니다. 이 데모는 판정 결과를 화면에 보여 주고 정상적으로 판정을 완료하면 0을 반환합니다. [15강](document-check-cli.md)에서는 규칙 위반을 자동화에서 구분할 수 있도록 1을 배정합니다. 잘못된 인자와 도움말은 `parse_args`가 먼저 종료를 요청하므로 결과를 출력하는 부분까지 도달하지 않습니다.

!!! warning "흔한 오해"
    `main`을 호출하는 것만으로 반환한 정수가 셸의 종료 코드에 반영되지는 않습니다. 실행 경계에서 `SystemExit`에 전달하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/modules-and-cli/demo.py
```

```python
--8<-- "examples/python-intermediate/modules-and-cli/demo.py"
```

```text
--8<-- "examples/python-intermediate/modules-and-cli/demo.expected"
```

인자를 생략하면 길이 5인 `Hello`가 기본 한도 5를 통과합니다. 예제 폴더를 현재 디렉터리로 바꿔 모듈 실행과 import를 비교할 수 있습니다.

```bash
cd examples/python-intermediate/modules-and-cli
python3 -m demo abcd --max-width 3
python3 -c 'import demo; print(demo.is_too_wide("abcd", 3))'
```

첫 명령은 `한도 초과`를 출력합니다. 두 번째 명령에서는 호출하는 쪽의 `print`가 `True`를 출력합니다. 자동 검사는 import만 했을 때 출력이 비어 있는지, 모듈 실행과 파일 실행이 모두 진입점을 거치는지, 문자열 한도와 인자 오류의 경계가 맞는지도 확인합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/modules-and-cli/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/modules-and-cli/practice_starter.py"
```

### 실습 1. 단어 수 함수 만들기

`count_words`에 앞뒤 공백과 연속 공백을 포함한 문자열을 전달하세요. 공백만 있는 입력도 시험하세요.

??? success "해설"
    `len(line.split())`으로 단어 수를 셉니다. 인자가 없는 `split()`은 연속 공백을 한 구분 영역으로 처리하고 빈 항목을 만들지 않습니다.

### 실습 2. 출력 방식을 옵션으로 고르기

`--label`이 있으면 접두사를 붙이고, 생략하면 정수만 출력하세요.

??? success "해설"
    `add_argument("--label", action="store_true")`를 선언합니다. `args.label` 값으로 접두사 `단어 수: `를 선택한 뒤 함수의 결과를 출력합니다.

### 실습 3. 실행 진입점 보호하기

직접 실행하면 기본 입력의 결과가 보이고 import하면 출력이 없는지 확인하세요.

??? success "해설"
    `if __name__ == "__main__":` 안에서 `raise SystemExit(main())`를 실행합니다. 자동 검사는 import한 모듈에서 공백 입력도 별도로 시험합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/modules-and-cli/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/modules-and-cli/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/modules-and-cli/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. python3 -m demo에서 demo 모듈의 __name__은 무엇인가요?"
    ??? success "정답과 해설"
        실행 대상 모듈은 최상위 코드 환경이 되어 `__main__`으로 실행됩니다.

??? question "Q2. import로 폭을 판단하려는 코드는 어느 함수를 사용하나요?"
    ??? success "정답과 해설"
        `is_too_wide`에 문자열과 한도를 전달하면 인자 파서와 터미널 출력 없이 결과를 받습니다.

??? question "Q3. main([])에 전달한 빈 목록은 어떤 의미인가요?"
    ??? success "정답과 해설"
        파서에 전달할 인자가 없다는 뜻입니다. 이 데모에서는 기본 문자열과 기본 폭을 사용합니다.

??? question "Q4. --max-width 0은 어디에서 거절되나요?"
    ??? success "정답과 해설"
        변환 함수가 `ArgumentTypeError`를 발생시키면 argparse가 사용법과 오류를 표준 오류로 쓰고 상태 2로 종료합니다.

??? question "Q5. main이 반환한 0은 어떤 코드에서 셸에 전달되나요?"
    ??? success "정답과 해설"
        진입점의 `raise SystemExit(main())`에서 전달합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 모듈의 규칙 함수는 import한 코드도 호출할 수 있다.
    2. 최상위 실행 환경에서는 __name__이 __main__이다.
    3. ArgumentParser에 위치 인자와 옵션의 기본 동작을 선언한다.
    4. 명시적 argv로 인자 파싱의 입력을 재현한다.
    5. SystemExit에 전달한 정수는 정상적인 프로세스 종료 시 상태가 된다.

!!! failure "가장 흔한 실수 3가지"
    - 파일 읽기나 인자 파싱을 모듈 최상위에서 실행
    - 정수 변환을 범위 검증으로 간주
    - 다른 함수에서 재사용할 규칙에 콘솔 출력까지 포함

다음 [14강. unittest와 경계 테스트](unittest-boundaries.md)에서는 임시 파일과 대역으로 코드의 정상 결과와 실패를 재현합니다.

## 더 읽기

- [Python 튜토리얼 · 모듈을 스크립트로 실행하기](https://docs.python.org/3.12/tutorial/modules.html#executing-modules-as-scripts)
- [__main__ · 실행 환경과 진입점 관용구](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)
- [argparse · type 변환](https://docs.python.org/3.12/library/argparse.html#type)
- [argparse · 파서 종료 메서드](https://docs.python.org/3.12/library/argparse.html#exiting-methods)
