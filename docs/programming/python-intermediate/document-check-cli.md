# 15. 종합 프로젝트 · 문서 검사 CLI

예상 소요 75분 · 선행 지식 중급 08~14강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    문서 읽기부터 규칙 판정과 종료 상태까지 연결하고 실제 프로세스에서 CLI 계약을 검증합니다.

## 이번 강의의 목표

- UTF-8 읽기, 줄 검사, 결과 출력과 종료 상태의 역할을 나눈다.
- 파일 단위의 읽기 실패에서 복구하고 유효한 문서의 검사를 이어 간다.
- 실제 명령의 표준 출력·표준 오류·종료 상태를 개별적으로 비교한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```bash
python3 examples/python-intermediate/document-check-cli/doccheck.py 없는문서.md 검사할문서.md
```

첫 문서가 없고 두 번째 문서의 한 줄에 끝 공백이 있습니다. 어느 스트림에서 각각 확인할 수 있을까요? 최종 종료 상태도 예측해 보세요.

## 이론 1. 줄 규칙의 입력과 출력 정하기

`check_lines`는 문자열을 순회하며 `Finding` 값 객체를 내놓습니다. 줄 번호는 1번부터 시작합니다. 줄 끝의 ASCII 공백·탭과 `len(line)`으로 잰 폭을 차례로 검사합니다. 한 줄에 최대 두 건이 나옵니다. 폭은 끝 공백을 포함한 유니코드 코드 포인트 수입니다.

`splitlines()`로 나눈 줄에는 줄바꿈 문자가 남지 않습니다. 빈 문서에는 검사할 줄이 없습니다. 발견한 문서·줄·규칙 순서대로 결과를 출력합니다.

!!! warning "흔한 오해"
    최대 폭과 같은 길이는 유효합니다. 규칙에서 `>=`를 쓰면 경계의 정상 줄도 위반으로 보고하게 됩니다.

## 이론 2. 파일 실패와 규칙 위반을 다른 경계에서 처리하기

`doccheck.py`는 명령줄에서 받은 파일을 입력 순서로 엽니다. 한 파일을 UTF-8로 읽어 디코딩이 끝난 뒤 그 문서의 규칙을 적용합니다. 따라서 뒤쪽에 잘못된 바이트가 있으면 그 문서에는 위반 판정이 나오지 않습니다. 기본 한도는 80입니다. 경로 생략 또는 `-`는 UTF-8 표준 입력을 한 번 읽습니다.

`UnicodeDecodeError`는 잘못된 UTF-8을, `OSError`는 경로 접근이나 읽기의 실패를 보고합니다. 두 오류는 표준 오류로 쓰고 다음 문서를 검사합니다. 위반과 전체 요약은 표준 출력에 남고, 읽기 오류가 있으면 상태 2를 반환합니다.

| 결과 | 표준 출력 | 표준 오류 | 종료 상태 |
|---|---|---|---|
| 위반 없이 완료 | 요약 | 비어 있음 | 0 |
| 위반을 발견하고 모두 읽음 | 위반 행과 요약 | 비어 있음 | 1 |
| 파일 읽기 또는 디코딩 실패 | 읽은 문서의 위반 행과 전체 요약 | 읽기 오류 진단 | 2 |
| 인자 오류 | 비어 있음 | 사용법과 인자 진단 | 2 |
| 도움말 요청 | 도움말 | 비어 있음 | 0 |

요약의 문서 수에는 실패한 입력도 포함됩니다. 이 예제는 문서 한 건씩 읽고 결과를 바로 출력합니다. 파일 전체와 줄 목록을 메모리에 두므로 입력 한 건의 크기는 작다고 가정합니다.

!!! warning "흔한 오해"
    요약에서 위반 건수만 검사하면 파일을 한 건도 성공적으로 읽지 못한 실행을 성공으로 처리할 수 있습니다.

## 이론 3. 통합 테스트에서 실제 실행 계약 비교하기

데모는 `TemporaryDirectory`에 파일을 만든 뒤 현재 인터프리터인 `sys.executable`로 `doccheck.py`를 시작합니다. `cwd`를 임시 디렉터리로 지정해 상대 경로를 열고 `capture_output=True`와 인코딩을 지정해 두 스트림을 문자열로 받습니다.

`subprocess.run`의 기본값인 `check=False`에서는 상태 1이나 2에서도 `CompletedProcess`를 받습니다. 데모의 각 사례는 `returncode`, `stdout`, `stderr`를 비교합니다. argparse의 사용법은 파이썬 버전이나 터미널 너비에 따라 포맷이 달라질 수 있어, 인자 오류 테스트에서는 사용법 줄의 시작과 고정 진단만 검증합니다.

!!! warning "흔한 오해"
    `main`을 직접 호출한 테스트는 반환값을 관찰할 수 있습니다. 셸에서 받는 실제 상태와 스트림을 확인하려면 새 프로세스에서 진입점을 실행하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/document-check-cli/demo.py
```

```python
--8<-- "examples/python-intermediate/document-check-cli/demo.py"
```

```text
--8<-- "examples/python-intermediate/document-check-cli/demo.expected"
```

데모는 다섯 CLI 실행을 검증합니다. 데모의 `stderr:` 뒤에는 표준 오류의 마지막 줄을 표시합니다.

??? info "문서 검사 CLI 전체 코드"
    ```python
    --8<-- "examples/python-intermediate/document-check-cli/doccheck.py"
    ```

파이프에서 문서 한 건을 넘겨도 검사할 수 있습니다. 다음 Bash 예제는 줄 끝 공백 위반을 한 건 표시하고 상태 `1`을 출력합니다.

```bash
printf '%s
' '끝 공백 ' | python3 examples/python-intermediate/document-check-cli/doccheck.py
printf '%s
' "$?"
```

## 직접 해 보기

```bash
python3 examples/python-intermediate/document-check-cli/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/document-check-cli/practice_starter.py"
```

### 실습 1. CRLF 문서가 한도에서 통과하는지 확인하기

`ok.md`에 길이 4인 첫 줄과 짧은 두 번째 줄을 CRLF 형식으로 쓰고 한도 4로 실행하세요. 각 스트림과 상태를 확인하세요.

??? success "해설"
    `write_bytes(b"abcd\r\nxy\r\n")`로 줄바꿈을 고정합니다. 상태 0과 위반 0건의 요약, 빈 표준 오류를 비교합니다.

### 실습 2. 규칙 위반 두 건의 순서 확인하기

`bad.md`의 두 번째 줄을 `abcd` 뒤에 탭을 붙여 만들고 한도 4로 실행하세요. 경로·줄 번호·진단 순서를 비교하세요.

??? success "해설"
    두 줄 모두 앞의 네 글자는 길이 4입니다. 두 번째 줄의 탭이 끝 공백 규칙을 위반하고 길이를 5로 늘립니다. 표준 출력에서 두 진단 모두 2행으로 나오고 종료 상태가 1인지 확인합니다.

### 실습 3. 부분 실패 뒤에도 다음 문서를 계속 검사하기

존재하지 않는 파일과 실습 2의 문서를 그 순서로 넘기세요. 오류 메시지와 위반 메시지의 스트림을 각각 비교하세요.

??? success "해설"
    상태 2와 표준 오류의 누락 파일 진단을 확인합니다. 표준 출력에는 다음 문서의 위반 두 건과 문서 2개·오류 1건의 요약이 그대로 남습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/document-check-cli/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/document-check-cli/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/document-check-cli/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 한 줄에 공백과 길이 위반이 모두 있으면 어떻게 집계하나요?"
    ??? success "정답과 해설"
        두 규칙이 각각 Finding을 내놓으므로 한 줄에서 위반 두 건을 집계합니다.

??? question "Q2. 문서 뒤쪽에서 UTF-8 디코딩이 실패하면 앞부분의 위반이 남나요?"
    ??? success "정답과 해설"
        문서 전체를 디코딩한 뒤 검사합니다. 이 문서의 위반은 보고하지 않고 표준 오류에 디코딩 실패를 남깁니다.

??? question "Q3. 위반이 있는데 뒤이어 파일 오류도 나오면 최종 종료 상태는 무엇인가요?"
    ??? success "정답과 해설"
        파일 오류를 우선하므로 상태 2입니다. 유효한 문서에서 수집한 위반은 표준 출력에 남습니다.

??? question "Q4. -를 인자로 두 번 넘기면 어느 경계에서 거절되나요?"
    ??? success "정답과 해설"
        입력 검사 단계에서 parser.error가 사용법과 진단을 표준 오류에 쓰고 상태 2로 끝냅니다.

??? question "Q5. subprocess에서 실패 상태 1과 2를 정상적인 테스트 결과로 비교하려면 어떻게 하나요?"
    ??? success "정답과 해설"
        기본 `check=False`를 그대로 사용하고 `CompletedProcess.returncode`를 기대값과 비교합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 문서 읽기와 규칙 검사의 입력을 분리한다.
    2. 각 줄의 지적 사항을 입력 순서대로 출력한다.
    3. 읽기 오류 다음에도 나머지 입력을 처리한다.
    4. 종료 상태의 우선순위와 스트림별 메시지를 정한다.
    5. 별도 프로세스에서 종료 상태와 두 스트림을 검증한다.

!!! failure "가장 흔한 실수 3가지"
    - UTF-8 오류를 무시하거나 대체 문자로 치환한 뒤 검사
    - 읽기 오류가 난 뒤 최종 상태를 위반 상태 1로 덮어씀
    - 표준 출력만 비교해 인자 오류와 정상 출력을 혼동

심화 연결 · [01강 설정](../python-advanced/attribute-lookup-and-descriptors.md) · [04강 비동기](../python-advanced/coroutines-and-event-loop.md) · [07강 제한 큐](../python-advanced/bounded-queues-and-shutdown.md) · [08강 성능](../python-advanced/timing-and-profiling.md) · [10강 동시 문서 검사기](../python-advanced/concurrent-document-checker.md)

## 더 읽기

- [argparse · ArgumentParser.error](https://docs.python.org/3.12/library/argparse.html#argparse.ArgumentParser.error)
- [pathlib · Path.read_text](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.read_text)
- [표준 타입 · str.splitlines](https://docs.python.org/3.12/library/stdtypes.html#str.splitlines)
- [subprocess · run](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)
- [sys · exit](https://docs.python.org/3.12/library/sys.html#sys.exit)
