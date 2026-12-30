# 10. 종합 프로젝트 · 동시 문서 검사기

예상 소요 80분 · 선행 지식 중급 14·15강, 심화 05~09강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    순차 CLI의 문서 검사 계약을 유지하면서 제출 작업을 제한하고, 취소와 실패 뒤 풀을 정리한 다음 같은 입력으로 성능을 확인합니다.

## 이번 강의의 목표

- [중급 15강 문서 검사 CLI](../python-intermediate/document-check-cli.md)의 규칙·오류 처리·종료 상태를 재사용한다.
- 완료 순서가 달라져도 보고를 입력 순서로 유지하며 대기 중인 작업과 결과를 제한한다.
- 오류·취소 경로와 순차 비교를 자동화하고, 반복 측정에 포함하는 구간을 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

첫 파일의 검사에 시간이 걸리고 둘째 파일이 먼저 끝났습니다. 둘째 결과를 화면에 즉시 쓰면 중급 CLI와 어떤 차이가 생길까요? 첫 파일을 기다리는 동안 수천 개의 파일을 제출한다면 어디에 결과가 쌓일까요?

## 이론 1. 기존 검사와 출력 계약을 유지하기

중급의 `inspect_document`는 UTF-8 문서를 읽고 `splitlines()`의 각 줄을 검사합니다. `print_report`는 입력 순서대로 위반과 요약은 표준 출력에, 읽기·디코딩 오류는 표준 오류에 기록합니다.

| 상황 | 상태 |
|---|---|
| 위반과 읽기 오류 없음 | 0 |
| 위반이 있고 읽기 오류 없음 | 1 |
| 파일 읽기·디코딩 오류가 있거나 인자가 잘못됨 | 2 |
| 동시 검사기에서 키보드 인터럽트 발생 | 130 |

`--jobs`는 양의 정수이며 기본값은 1입니다. 1이거나 표준 입력(경로 생략 또는 `-`)이 포함되면 메인 스레드에서 순차로 검사합니다.

!!! warning "흔한 오해"
    같은 경로가 두 번 등장하면 두 번 보고합니다. 입력을 집합으로 바꾸면 이 계약이 깨집니다.

## 이론 2. 실행 작업 수와 제출 작업 수를 함께 제한하기

`max_workers`는 스레드 수를 제한합니다. 예제는 처음에 최대 `jobs`개만 제출하고 가장 앞의 `Future.result()`를 기다립니다. 보고서를 넘긴 뒤 다음 결과가 필요할 때 한 개를 추가합니다. 첫 파일이 유독 느리면 스레드가 비어도 뒤쪽 결과는 제출 범위 안에 머뭅니다.

!!! warning "흔한 오해"
    상한은 파일 개수입니다. 큰 단일 문서의 메모리도 줄이려면 [09강](memory-measurement.md)의 스트리밍을 검토하세요. 줄 단위로 바꿀 때는 `splitlines()`가 인식하는 구분자를 보존해야 합니다.

## 이론 3. 실패, 취소, 측정 경계 확인하기

읽기 오류가 나도 뒤 문서를 검사합니다. 예상 밖의 작업 예외는 `Future.result()`에서 다시 발생합니다. 소비 중에 멈추면 `closing()`이 생성기를 닫고, `finally`가 `shutdown(wait=True, cancel_futures=True)`로 풀을 정리합니다.

!!! warning "흔한 오해"
    취소는 아직 시작하지 않은 작업에 적용합니다. 실행 중인 파일 읽기는 종료를 기다리며, 인터럽트 전 출력은 그대로 남습니다.

같은 임시 로컬 파일로 CLI를 번갈아 실행하고 매번 종료 코드와 두 출력을 비교합니다. 측정은 프로세스 시작부터 읽기·검사·풀 종료·출력 캡처까지 포함합니다. 파일 생성과 비교는 구간 밖입니다. 중앙값은 OS 캐시와 작업 크기, 풀 시작 비용의 영향을 받습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

다음 명령으로 공개 문서를 검사합니다. 위반이 있으면 상태 1을 반환합니다.

```bash
python3 examples/python-advanced/concurrent-document-checker/demo.py --jobs 3 README.md CONTRIBUTING.md
```

```python
--8<-- "examples/python-advanced/concurrent-document-checker/demo.py"
```

자동 예제는 표준 입력으로 정상 문서 한 줄을 보냅니다.

```text
--8<-- "examples/python-advanced/concurrent-document-checker/demo.expected"
```

## 직접 해 보기

```bash
python3 examples/python-advanced/concurrent-document-checker/practice_starter.py
```

```python
--8<-- "examples/python-advanced/concurrent-document-checker/practice_starter.py"
```

### 실습 1. 순차 CLI의 동작 기록하기

위반 문서, 없는 경로, 잘못된 UTF-8 문서, 정상 문서 순으로 인자를 전달하고 종료 상태와 두 스트림을 저장하세요.

??? success "해설"
    `subprocess.run(capture_output=True)`로 두 스트림을 분리해 바이트로 받습니다. `check=True`를 생략하면 잘못된 상태를 예외로 바꾸기 전에 반환값에서 1과 2를 검사할 수 있습니다.

### 실습 2. 동시 실행에서 같은 보고 얻기

같은 입력을 `--jobs 3`으로 실행해 실습 1의 세 결과와 비교하세요. 위반만 있는 입력, 중복 경로, 표준 입력도 확인하세요.

??? success "해설"
    `(returncode, stdout, stderr)`를 통째로 비교하면 보고 순서가 바뀌는 경우까지 감지합니다. 별도 퀴즈는 이벤트와 제어된 실행기를 사용해 앞 작업 대기, 제출 범위, 취소 뒤 정리를 확인합니다.

### 실습 3. 비교하는 구간을 정하고 성능 검증하기

서로 같은 문서를 두 CLI로 반복 검사하세요. 한쪽을 항상 먼저 실행하지 않고, 모든 표본에서 결과 일치 여부를 확인하세요.

??? success "해설"
    `perf_counter()`로 호출 전후 차이를 기록하고 구간 밖에서 결과를 비교합니다. `--measure`로 각 중앙값을 출력하세요. 자동 검사는 출력과 종료 상태 및 표본 생성만 확인합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/concurrent-document-checker/practice_solution.py
    python3 examples/python-advanced/concurrent-document-checker/practice_solution.py --measure
    ```

    ```python
    --8<-- "examples/python-advanced/concurrent-document-checker/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/concurrent-document-checker/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 두 번째 작업이 먼저 끝나면 어떤 보고서가 먼저 나오나요?"
    ??? success "정답과 해설"
        앞 `Future`를 기다리므로 첫 파일의 보고서부터 나옵니다. `jobs=2`라면 첫 보고를 읽을 때까지 세 번째 경로를 제출하지 않습니다.

??? question "Q2. UTF-8 읽기 오류가 생기면 다음 문서도 검사하나요?"
    ??? success "정답과 해설"
        파일 오류는 보고서의 오류 항목으로 처리합니다. 나머지 파일을 검사하고 최종 종료 상태를 2로 집계합니다.

??? question "Q3. 예상하지 못한 작업 예외는 어디에서 확인하나요?"
    ??? success "정답과 해설"
        해당 `Future.result()`가 예외를 다시 던집니다. 풀을 닫은 뒤 호출자가 예외를 받고, 새 호출에서는 새 풀을 사용합니다.

??? question "Q4. 취소가 들어오면 실행 중인 읽기는 어떻게 되나요?"
    ??? success "정답과 해설"
        아직 시작하지 않은 작업은 취소할 수 있습니다. 진행 중인 작업이 반환할 때까지 기다리고 나서 풀을 종료합니다.

??? question "Q5. 빈 입력과 작업 수 0을 어떻게 다루나요?"
    ??? success "정답과 해설"
        스케줄러의 빈 반복자는 보고서 0개를 생성합니다. CLI에 경로 인자가 없으면 표준 입력이 한 건 들어옵니다. 작업 수 0은 두 진입점 모두 거절합니다.

```bash
python3 examples/python-advanced/concurrent-document-checker/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 기존 줄 규칙과 종료 상태를 재사용한다.
    2. 워커 수와 제출한 작업 수를 함께 제한한다.
    3. 입력 순서대로 두 출력 스트림에 보고한다.
    4. 읽기 오류에서 복구하고, 중단 시 대기 작업을 취소한 뒤 실행 중인 작업을 기다린다.
    5. 성능 표본마다 순차 구현과 결과가 같은지 검증한다.

!!! failure "가장 흔한 실수 3가지"
    - 워커만 제한하고 경로 전체를 한꺼번에 제출
    - 완료되는 순서대로 워커에서 직접 출력
    - 실패 뒤 풀 종료를 기다리지 않고 성공을 보고

이전 · [09강 메모리 측정과 최적화](memory-measurement.md) · [Python 심화 학습 경로](index.md) · [중급 15강 문서 검사 CLI](../python-intermediate/document-check-cli.md)

## 더 읽기

- [concurrent.futures · Executor.shutdown](https://docs.python.org/3.12/library/concurrent.futures.html#concurrent.futures.Executor.shutdown)
- [concurrent.futures · ThreadPoolExecutor](https://docs.python.org/3.12/library/concurrent.futures.html#concurrent.futures.ThreadPoolExecutor)
- [concurrent.futures · Future.result](https://docs.python.org/3.12/library/concurrent.futures.html#concurrent.futures.Future.result)
- [contextlib · closing](https://docs.python.org/3.12/library/contextlib.html#contextlib.closing)
- [subprocess · run](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)
- [time · perf_counter](https://docs.python.org/3.12/library/time.html#time.perf_counter)
