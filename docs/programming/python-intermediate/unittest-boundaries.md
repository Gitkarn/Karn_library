# 14. unittest와 경계 테스트

예상 소요 55분 · 선행 지식 중급 10·11·13강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    실제 임시 파일로 입출력 계약을 확인하고 테스트 대역으로 읽기 실패를 재현합니다.

## 이번 강의의 목표

- TestCase에서 결과와 발생해야 할 예외를 검증한다.
- 테스트마다 임시 디렉터리를 만들고 정리를 등록한다.
- Mock의 side_effect와 호출 단언으로 읽기 의존성을 검증한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "note.md"
    path.write_text("본문", encoding="utf-8")
print(path.exists())
```

마지막 줄에서 파일이 남아 있을까요? 파일을 만들고 나서 테스트가 실패한다면 어느 시점에 정리할 수 있을까요?

## 이론 1. 경계마다 관찰할 결과 고르기

`unittest.TestCase`를 상속하고 관례대로 `test_`로 시작하는 메서드를 정의합니다. 예제의 기본 로더가 그 메서드들을 수집합니다. 실제 UTF-8 파일을 만든 뒤 `assertEqual`로 읽은 줄 수를 비교하고, 누락된 경로에서는 `assertRaises(FileNotFoundError)`로 실패 계약을 확인합니다. 호출이 성공하거나 검사하는 타입 계열 밖의 예외가 발생하면 이 테스트는 통과하지 않습니다.

`with self.assertRaises(...):` 블록은 실패가 예상되는 호출로 좁힙니다. 예를 들어 입력 준비 중에도 같은 타입의 예외가 발생할 수 있으면 그 준비는 블록 밖에서 마칩니다. 메시지도 계약일 때는 실습의 `assertRaisesRegex`처럼 예외 타입과 메시지 패턴을 함께 확인합니다.

!!! warning "흔한 오해"
    실패를 기대하는 호출과 준비 작업을 같은 assertRaises 블록에 넣으면 준비 중의 예외를 검증 결과로 잘못 받아들일 수 있습니다.

## 이론 2. 임시 디렉터리를 테스트마다 만들기

예측 코드에서 `with`를 벗어나면 보통 `TemporaryDirectory`가 디렉터리와 내용을 정리하므로 `False`가 출력됩니다. 예제의 `setUp`은 테스트 메서드마다 새 위치를 준비합니다. `self.enterContext(TemporaryDirectory())`는 컨텍스트에 진입해 디렉터리 문자열을 돌려주고, 컨텍스트의 종료 처리를 정리 콜백으로 등록합니다. 등록 뒤 `setUp`의 다른 부분이 실패해도 unittest가 정리 콜백을 실행합니다.

하나의 테스트는 지정된 경로에 파일을 만들고, 누락 파일 테스트는 경로 객체만 준비합니다. `Path(directory) / "note.md"`로 경로를 만드는 일과 그 경로에 파일이 존재하는지는 별개입니다. 테스트에서는 임시 경로의 절대 이름도 순서도 가정할 필요가 없습니다.

!!! warning "흔한 오해"
    같은 이름의 파일을 공유 작업 폴더에 만들면 앞선 테스트나 다른 실행의 데이터가 남아 누락 경로 사례가 달라질 수 있습니다.

## 이론 3. 대역을 전달해 원하는 실패 재현하기

`line_count(path, read=...)`의 기본값은 실제로 파일을 읽는 `read_document`입니다. 대역을 주입하는 테스트는 `Mock(side_effect=PermissionError("읽기 거부"))`를 넘깁니다. 이 객체가 호출되면 예외를 발생시키므로 실행 계정이나 운영체제의 권한에 기대지 않고 호출자의 오류 처리 계약을 관찰할 수 있습니다.

`read.assert_called_once_with(self.path)`는 대역이 정확히 한 번 호출되었고 경로 인자도 맞는지 검사합니다. 이 검증은 호출 방식이 계약에 포함될 때 가치가 있습니다. 실제 파일 사례는 파일 시스템과 UTF-8 읽기 동작을 맡고, 대역 사례는 호출자에게 권한 오류가 전달되는 동작을 맡습니다.

!!! warning "흔한 오해"
    Mock으로 재현한 PermissionError는 운영체제가 그 경로에 접근을 거부할 것이라는 증거가 되지 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/unittest-boundaries/demo.py
```

```python
--8<-- "examples/python-intermediate/unittest-boundaries/demo.py"
```

```text
--8<-- "examples/python-intermediate/unittest-boundaries/demo.expected"
```

데모는 로더로 세 테스트를 모은 뒤 `TextTestRunner`로 실행합니다. 성공하면 실행 수를 표시하며, 실패하면 자세한 결과를 출력하고 상태 1로 끝납니다. 러너의 실행 시간은 환경마다 달라 성공 요약에서 제외합니다. 일반 unittest 출력도 보고 싶다면 예제 폴더에서 `python3 -m unittest -v demo.LineCountTests`를 실행하세요.

## 직접 해 보기

```bash
python3 examples/python-intermediate/unittest-boundaries/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/unittest-boundaries/practice_starter.py"
```

### 실습 1. 임시 파일의 첫 줄 읽기

`test_first_line`에서 한글 두 줄을 쓰고 `read_title`이 첫 줄을 돌려주는지 확인하세요.

??? success "해설"
    `self.path.write_text`에 UTF-8을 지정하고 두 줄을 기록합니다. `assertEqual(read_title(self.path), "첫 줄")`로 같은 값을 비교합니다.

### 실습 2. 빈 문서의 실패 계약 확인하기

`test_empty_document`에서 빈 파일을 만든 뒤 제목 읽기를 호출하세요. 메시지도 맞는지 확인하세요.

??? success "해설"
    빈 문자열을 파일에 쓴 뒤 `assertRaisesRegex(ValueError, "^제목이 없습니다$")`로 호출 한 줄을 감쌉니다. 경로가 존재하는 상태에서 내용 때문에 실패하는지 확인할 수 있습니다.

### 실습 3. 읽기 오류를 대역으로 재현하기

`test_read_error`에서 파일을 만들지 않고 읽기 오류와 대역 호출을 검증하세요. 작성 후 예제 폴더에서 `python3 -m unittest -v practice_starter.TitleTests`로 세 메서드를 실행할 수 있습니다.

??? success "해설"
    `Mock(side_effect=OSError("읽기 실패"))`를 `read=`로 주입합니다. `assertRaises(OSError)`로 전파를 확인하고 `assert_called_once_with(self.path, encoding="utf-8")`로 경로와 인코딩을 확인합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/unittest-boundaries/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/unittest-boundaries/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/unittest-boundaries/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 기본 unittest 로더가 테스트 메서드를 찾는 접두사는 무엇인가요?"
    ??? success "정답과 해설"
        메서드 이름을 `test_`로 시작합니다. 테스트 클래스는 `unittest.TestCase`를 상속합니다.

??? question "Q2. assertRaises 안에 준비 작업을 넣으면 왜 위험한가요?"
    ??? success "정답과 해설"
        준비 작업이 예상한 타입의 예외를 먼저 발생시키면 대상 함수를 호출하지 않은 테스트도 통과할 수 있습니다.

??? question "Q3. enterContext로 임시 경로를 준비하면 언제 정리하나요?"
    ??? success "정답과 해설"
        unittest가 테스트의 정리 콜백을 실행할 때입니다. 등록 뒤 `setUp`이 실패한 경우에도 콜백을 실행합니다.

??? question "Q4. Mock의 side_effect에 예외 인스턴스를 넣으면 언제 그 예외가 발생하나요?"
    ??? success "정답과 해설"
        대역을 생성할 때는 설정만 저장됩니다. 대역을 호출하면 해당 예외가 발생합니다.

??? question "Q5. 대역을 함께 써도 실제 파일 테스트가 필요한 이유는 무엇인가요?"
    ??? success "정답과 해설"
        실제 파일 사례로 경로 접근, UTF-8 디코딩, 줄 나누기가 연결되는 과정을 확인할 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. TestCase의 단언은 관찰할 결과와 기대값을 표현한다.
    2. 예외 검사는 실패해야 하는 호출만 좁게 감싼다.
    3. 테스트마다 임시 경로를 준비하고 정리를 등록한다.
    4. 테스트 대역으로 필요한 예외를 재현한다.
    5. 실제 파일과 대역은 각자 관찰할 경계가 있다.

!!! failure "가장 흔한 실수 3가지"
    - 테스트 여러 개가 같은 작업 파일을 읽고 씀
    - 권한 오류 재현을 실행 계정의 권한에 맡김
    - 읽기 실패 자체와 대역이 전달받은 인자를 혼동

다음 [15강. 종합 프로젝트 · 문서 검사 CLI](document-check-cli.md)에서는 파일 경계와 인자 파서를 조립하고, 별도 프로세스에서 출력과 종료 상태를 함께 검사합니다.

## 더 읽기

- [unittest · TestCase 단언 메서드](https://docs.python.org/3.12/library/unittest.html#unittest.TestCase)
- [unittest · enterContext](https://docs.python.org/3.12/library/unittest.html#unittest.TestCase.enterContext)
- [tempfile · TemporaryDirectory](https://docs.python.org/3.12/library/tempfile.html#tempfile.TemporaryDirectory)
- [unittest.mock · side_effect](https://docs.python.org/3.12/library/unittest.mock.html#unittest.mock.Mock.side_effect)
- [unittest.mock · assert_called_once_with](https://docs.python.org/3.12/library/unittest.mock.html#unittest.mock.Mock.assert_called_once_with)
