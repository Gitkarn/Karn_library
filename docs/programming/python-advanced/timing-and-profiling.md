# 08. 실행 시간 측정과 프로파일링

예상 소요 60분 · 선행 지식 중급 09·14·15강, 심화 06·07강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    기준 구현과 같은 결과를 내는지 확인한 뒤, 프로파일로 병목 가설을 점검하고 같은 조건에서 반복 측정합니다.

## 이번 강의의 목표

- 측정하는 구간, 입력 특성, 관찰할 지표를 정해 병목 가설을 만든다.
- `timeit`으로 동일한 작업을 반복하고 시스템 상태에 따라 달라지는 값을 해석한다.
- `cProfile`로 중급 검사 규칙의 반복 호출을 확인하고 결과 비교를 자동화한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

12개 문서의 이름은 서로 다르지만 본문 종류는 두 가지뿐입니다. 이름은 유지하고 같은 본문은 한 번만 검사한다면 어떤 함수의 호출이 줄어들까요? 동일한 문서 이름 또는 같은 위반 개수만 보고 비교해도 충분할까요?

## 이론 1. 같은 작업의 경계 정하기

먼저 기준 입력과 정확성 계약을 적습니다. 실습에서는 [중급 CLI](../python-intermediate/document-check-cli.md)의 `check_lines`를 사용하고, 같은 너비와 같은 UTF-8 문서 스냅샷에서 문서 순서·이름·줄 번호·메시지까지 비교합니다. 파일 읽기를 마친 메모리 내 본문만 검사합니다. 전체 CLI 실행을 최적화하려면 별도로 파일 I/O, 실행기와 큐, 결과 출력까지 포함해서 측정합니다.

입력에 중복 본문이 많으면 `check_lines`가 같은 일을 반복하므로, 한 번 계산한 위반을 같은 배치 안에서 재사용하면 검사 호출이 줄어듭니다. 반대로 고유 본문이 대부분이면 딕셔너리 조회와 저장 비용이 추가됩니다. 먼저 중복이 많은 입력에서 가설을 검증하고, 모두 다른 본문과 다양한 크기의 입력에서도 비교해 적용 범위를 정합니다.

!!! warning "흔한 오해"
    총 위반 수가 같아도 다른 문서 또는 다른 줄의 위반을 보고했을 수 있습니다. 합계에 더해 전체 결과를 비교하고, 다르면 성능 비교를 중지하세요.

## 이론 2. timeit으로 반복 측정하기

`Timer(callable).repeat(repeat=5, number=50)`은 50회 실행한 구간의 시간을 표본 하나로 얻고 이 과정을 다섯 번 반복합니다. 예제는 두 함수에 같은 입력을 주고 입력 구성이나 출력 작업은 측정 안에 넣지 않습니다. `min(samples) / 50`은 관측한 가장 짧은 구간을 실행 횟수로 나눈 값입니다. 보고서에는 대상 구간, 입력 크기, 반복 조건과 함께 여러 표본을 기록하면 어떤 환경에서 관측한 값인지 비교하기 쉽습니다.

`timeit`은 기본적으로 측정 동안 순환 가비지 수집을 비활성화합니다. 가비지 수집 비용을 포함하려면 양쪽의 설정에서 `gc.enable()`을 실행하는 등 조건을 맞춥니다. 예제의 기본 실행은 결과 일치만 출력합니다. 시간을 직접 보려면 `--measure` 옵션을 사용하세요.

!!! warning "흔한 오해"
    한 번 얻은 시간이나 최솟값은 운영 환경의 응답 지연을 보장하지 않습니다. 예제의 자동 검사는 초 단위 수치나 두 함수의 속도 순위를 고정하지 않습니다.

## 이론 3. cProfile로 반복 호출 찾기

`cProfile.Profile().runcall(function, ...)`은 실행 결과를 돌려주면서 호출 통계를 기록합니다. `pstats.Stats`의 `ncalls`는 호출 수를, `tottime`은 그 함수 자체에서 보낸 시간, `cumtime`은 그 함수와 하위 호출에 누적된 시간을 나타냅니다. 이 구분은 호출이 높은 단계와 실제로 비용이 드는 하위 단계를 따로 살필 때 유용합니다. 제너레이터 함수의 통계에는 재개가 여러 번 포함될 수 있으므로 예제에서는 `check_lines` 통계의 감소를 비교하고 그 값을 문서 수와 같다고 해석하지 않습니다.

본문별 결과를 한 호출 안에서만 보관해 다른 너비의 결과가 섞이지 않게 합니다. 결과의 순서와 모든 위반을 비교한 다음 호출 수가 감소했는지를 확인합니다. `--profile`로 누적 시간 기준의 표를 볼 수 있습니다. 프로파일러의 계측 비용이 있으므로 속도 비교가 필요한 구간은 프로파일러를 끈 상태에서 `timeit`으로 재측정합니다.

!!! warning "흔한 오해"
    호출 수가 줄었다고 응답 시간도 줄었다고 결론 내리면 딕셔너리 비용이나 파일 읽기 등 다른 구간을 놓칩니다. 이 예제의 단일 호출 프로파일은 별도 워커 프로세스까지 자동으로 합치지도 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/timing-and-profiling/demo.py
```

```python
--8<-- "examples/python-advanced/timing-and-profiling/demo.py"
```

```text
--8<-- "examples/python-advanced/timing-and-profiling/demo.expected"
```

기준 함수는 제목마다 입력을 다시 순회하고 비교 함수는 한 번 집계합니다. 빈도 딕셔너리가 같을 때 다음 명령으로 측정값을 볼 수 있습니다.

```bash
python3 examples/python-advanced/timing-and-profiling/demo.py --measure
```

## 직접 해 보기

```bash
python3 examples/python-advanced/timing-and-profiling/practice_starter.py
```

```python
--8<-- "examples/python-advanced/timing-and-profiling/practice_starter.py"
```

### 실습 1. 순차 보고서로 기준 결과 정하기

문서 이름과 순서를 지키고 각 본문에 중급 줄 규칙을 적용하세요. 다른 이름에 같은 본문이 있거나 빈 본문이 있을 때도 문서 결과가 들어가는지 확인하세요.

??? success "해설"
    `(이름, 위반 튜플)`을 문서마다 얻습니다. 위반이 없더라도 빈 튜플을 갖는 결과를 남깁니다.

### 실습 2. 중복 본문의 검사 결과 재사용하기

같은 본문이 반복될 때 규칙을 다시 호출하지 않도록 수정하세요. 캐시가 있는 경우와 없는 경우에 문서별 보고서가 같아야 합니다.

??? success "해설"
    본문으로 조회할 표를 함수 안에 두고 위반 튜플을 재사용합니다. 너비 한도는 한 호출에서 일정하며, 다음 호출은 새 표로 시작합니다.

### 실습 3. 동일 입력의 호출 통계 비교하기

같은 입력을 두 구현에 주고 `cProfile`로 `check_lines` 호출을 관찰하세요. 답안의 실행 명령에 `--profile`을 붙이면 상위 함수 표를 볼 수 있습니다.

??? success "해설"
    `Profile.runcall`로 얻은 결과부터 비교하고 `Stats`에서 같은 함수의 호출 수를 조회합니다. 프로파일의 시간과 함수 나열 순서는 기대 출력에 포함하지 않습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/timing-and-profiling/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/timing-and-profiling/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/timing-and-profiling/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 위반 수가 같고 보고 순서가 바뀌면 같은 결과인가요?"
    ??? success "정답과 해설"
        이 CLI 계약에는 보고 순서가 포함되므로 전체 보고서 비교가 실패해야 합니다.

??? question "Q2. repeat=3과 number=4를 같이 쓰면 무엇을 검증할 수 있나요?"
    ??? success "정답과 해설"
        표본은 세 개이고 측정할 함수는 열두 번 호출됩니다. 퀴즈는 시간 대신 이 횟수를 확인합니다.

??? question "Q3. cProfile에서 검사 함수의 호출 수와 실행 결과를 함께 얻을 수 있나요?"
    ??? success "정답과 해설"
        `runcall`의 반환값이 검사 결과이고, 프로파일을 읽는 `pstats.Stats`가 호출 통계를 제공합니다.

??? question "Q4. 중복 본문을 재사용한다는 가설은 어떤 지표로 검증하나요?"
    ??? success "정답과 해설"
        보고서가 같고 재사용 쪽의 `check_lines` 호출 지표가 감소하는지 확인합니다.

??? question "Q5. 너비를 바꿔 다시 검사하면 어떻게 되나요?"
    ??? success "정답과 해설"
        새 너비를 적용하고 이번 호출에 한해 결과를 재사용합니다. 퀴즈는 너비 3에서 길이 초과 위반이 사라지는지 확인합니다.

```bash
python3 examples/python-advanced/timing-and-profiling/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 입력과 결과 계약을 고정하고 포함할 구간을 정한다.
    2. 동일한 반복 횟수와 설정으로 `timeit` 표본을 얻는다.
    3. `cProfile`의 호출 수와 자체 시간·누적 시간을 구분한다.
    4. 최적화 전후의 결과와 관찰하려던 지표를 함께 확인한다.
    5. 다른 입력 분포에서도 같은 가설이 성립하는지 실험한다.

!!! failure "가장 흔한 실수 3가지"
    - 총 위반 개수만으로 동등성을 판단
    - 준비 또는 출력 비용을 한쪽의 측정에만 포함
    - 특정 밀리초 수치를 회귀 검사의 기대값에 기록

09강 메모리 측정과 최적화, 10강 종합 프로젝트는 집필 예정입니다. [Python 심화 학습 경로](index.md)에서 후속 주제를 확인할 수 있습니다.

## 더 읽기

- [timeit · Timer API와 반복 측정](https://docs.python.org/3.12/library/timeit.html#timeit.Timer)
- [timeit · 표본과 최소 시간 해석](https://docs.python.org/3.12/library/timeit.html#timeit.Timer.repeat)
- [cProfile · Profile 객체](https://docs.python.org/3.12/library/profile.html#profile.Profile)
- [pstats · 통계 해석과 정렬](https://docs.python.org/3.12/library/profile.html#pstats.Stats)
