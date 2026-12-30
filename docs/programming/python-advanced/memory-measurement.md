# 09. 메모리 측정과 최적화

예상 소요 60분 · 선행 지식 중급 08·09강, 심화 03·08강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    같은 결과를 내는 구현에서 추적 구간을 맞춰 현재·최고 할당량을 관찰하고, 입력 중복률에 따라 캐시와 스트리밍의 비용을 비교합니다.

## 이번 강의의 목표

- `tracemalloc`의 추적 시작점과 Python 메모리 블록의 범위를 설명한다.
- 현재 사용량, 최고 사용량, 두 스냅샷 사이의 순변화를 구분한다.
- 일괄 처리·스트리밍·제한 캐시의 결과를 확인하고, 시간과 메모리를 따로 측정한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

한 번에 읽은 줄 목록을 계산 직후 버렸습니다. 계산 뒤 현재 할당량이 거의 돌아왔다면 목록을 만드는 동안의 비용은 어디에서 확인할까요? 같은 줄이 자주 반복될 때 정규화 결과를 저장하면 이 비용은 어떻게 달라질까요?

## 이론 1. 추적할 구간 정하기

`tracemalloc.start()` 이후 수집된 메모리 블록을 관찰합니다. 기존에 만든 입력 객체의 할당 기록이 필요하면 그 입력을 만들기 전에 추적을 시작합니다. 예제에서 비교하는 것은 합성 줄을 만들고 정규화해 전체 글자 수를 합하는 구간입니다. 입력 파일의 읽기, 운영체제의 파일 캐시, 별도 프로세스의 메모리는 측정 범위 밖입니다.

`tracemalloc`은 Python에서 추적하는 메모리 할당을 기록합니다. 프로세스 RSS에는 네이티브 할당과 할당기가 OS에 아직 돌려주지 않은 메모리도 포함될 수 있습니다.

!!! warning "흔한 오해"
    같은 프로세스의 다른 스레드 할당도 섞일 수 있습니다. 여기서는 작업을 하나씩 실행합니다.

## 이론 2. 현재·최고·스냅샷 구분하기

`get_traced_memory()`가 반환하는 현재 값은 조회 시점에 추적 중인 블록의 합이고 최고 값은 관찰된 최대치입니다. 먼저 현재량을 기준으로 저장하고 `reset_peak()`로 최고 값을 당시 현재량으로 맞춥니다. 작업을 마친 뒤 두 값에서 기준량을 빼면 각각 현재 증분과 최고 증분입니다. `reset_peak()` 뒤에도 추적 기록은 유지됩니다.

`take_snapshot()`은 캡처 순간에 살아 있는 추적 블록을 담습니다. `after.compare_to(before, "lineno")`의 차이에서 어떤 줄에 할당이 남았는지 살펴볼 수 있습니다. 두 캡처 사이에 생성되고 해제된 임시 목록은 스냅샷 차이에 남지 않아도 최고 값에는 반영될 수 있습니다. 스냅샷과 상세 트레이스백에도 비용이 있으므로 예제는 최고 값을 먼저 읽고 필요할 때만 두 번째 스냅샷을 캡처합니다. 시작한 추적은 작업이 실패해도 `finally`에서 종료합니다.

!!! warning "흔한 오해"
    종료 직전의 스냅샷만 보면 중간에 확보했다가 해제한 메모리의 최고치를 놓칩니다.

## 이론 3. 결과를 맞추고 비용 비교하기

| 방법 | 관찰할 비용 |
|---|---|
| 일괄 처리 | 모든 줄을 목록에 넣으면 재순회하기 쉽고, 합계 계산이 끝날 때까지 목록을 유지한다. |
| 스트리밍 | 합계까지 한 줄씩 전달해 줄 목록을 생략한다. 중간 단계나 소비자가 값을 모으면 메모리 절감 폭은 달라진다. |
| 스트리밍과 제한 캐시 | 반복되는 줄을 정규화하는 일을 줄인다. 인자와 반환값을 보관하며, 고유한 줄이 계속 들어오면 적중 없이 조회·저장 비용이 든다. |

여기서는 세 방법 모두 정규화 뒤 전체 글자 수라는 같은 값을 반환합니다. 추적 없이 시간을 반복 측정한 다음 별도 실행으로 할당을 봅니다. 캐시 실험은 매번 `cache_clear()`로 콜드 상태에서 시작하고, 작업 한 번 안에서 발생한 적중과 작업 종료 직후 남은 항목을 관찰합니다. `maxsize`는 항목 수 한도입니다. 항목의 크기가 커지면 같은 한도에서도 바이트 수가 늘어날 수 있습니다. 시간이나 메모리의 우열은 입력 크기·중복률·실행 환경에 따라 달라집니다.

!!! warning "흔한 오해"
    캐시의 항목 수를 제한해도 보관 바이트 수와 실행 시간은 입력에 따라 달라집니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/memory-measurement/demo.py
python3 examples/python-advanced/memory-measurement/demo.py --measure
```

```python
--8<-- "examples/python-advanced/memory-measurement/demo.py"
```

`--measure`는 시간 중앙값과 현재·최고 증분도 출력합니다.

```text
--8<-- "examples/python-advanced/memory-measurement/demo.expected"
```

## 직접 해 보기

```bash
python3 examples/python-advanced/memory-measurement/practice_starter.py
```

```python
--8<-- "examples/python-advanced/memory-measurement/practice_starter.py"
```

### 실습 1. 한 번만 순회해 합계 내기

빈 줄과 대소문자 변환 뒤 길이가 바뀌는 문자열을 포함해 스트리밍 합계를 구하세요. 목록으로 계산한 합계와 확인하세요.

??? success "해설"
    제너레이터 식에서 각 줄을 정규화하고 `len`을 적용해 `sum`으로 바로 소비합니다. 예를 들어 `ß`는 `casefold()` 뒤 두 글자이므로 변환 후에 길이를 재야 합니다.

### 실습 2. 캐시 한도와 적중 비교하기

최대 두 줄을 저장하도록 캐시를 설정하고 두 줄이 번갈아 나오는 경우와 모두 다른 경우의 적중 횟수를 비교하세요.

??? success "해설"
    `lru_cache(maxsize=2)`로 정규화 함수를 감쌉니다. 첫 경우 처음 접한 두 값 뒤부터 재사용하고, 두 번째 경우는 각 값이 처음 등장하므로 재사용하지 못합니다. 비교할 때 입력마다 `cache_clear()`로 상태를 초기화합니다.

### 실습 3. 남은 할당과 순간 최고치 비교하기

캐시를 비운 뒤 측정하고 스냅샷 차이를 확인하세요. 일부러 예외를 던지는 작업을 측정한 다음 다시 정상 작업을 실행해 보세요.

??? success "해설"
    시작 스냅샷과 기준량을 얻고 작업 직후 현재·최고 값을 읽은 뒤 두 번째 스냅샷을 찍습니다. `finally`에서 자신이 시작한 추적을 중단하면 예외가 호출자에게 전파된 뒤 새 측정을 시작할 수 있습니다. 회귀에서는 값의 관계와 결과를 확인하고 바이트 수는 기록하지 않습니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/memory-measurement/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/memory-measurement/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/memory-measurement/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 추적 시작 전에 만든 입력의 할당 위치도 스냅샷에 보이나요?"
    ??? success "정답과 해설"
        시작 전에 만들어진 블록의 할당 기록은 수집되지 않습니다. 퀴즈는 측정 중 새로 살아 있는 블록을 스냅샷 차이에서 확인합니다.

??? question "Q2. 임시 목록을 버리면 최고 값도 바로 낮아지나요?"
    ??? success "정답과 해설"
        해제하면 현재 값이 낮아질 수 있습니다. 최고 값에는 이전 정점이 남고 `reset_peak()`를 호출하면 현재량부터 새로 관찰합니다.

??? question "Q3. maxsize=32는 무슨 한도인가요?"
    ??? success "정답과 해설"
        보관할 캐시 항목 수입니다. 적중 횟수는 키가 얼마나 자주 돌아오는지에 따라 달라집니다.

??? question "Q4. 스트리밍 입력을 계산한 뒤 같은 반복자로 다시 계산하면 어떻게 되나요?"
    ??? success "정답과 해설"
        첫 계산에서 소진한 반복자는 남은 값을 주지 않습니다. 매번 같은 데이터를 공급하려면 예제의 `lines()`처럼 새 반복자를 만듭니다.

??? question "Q5. 작업이 예외를 내면 다음 측정은 어떻게 준비하나요?"
    ??? success "정답과 해설"
        `finally`에서 현재 측정이 시작한 추적을 중단하고 예외는 호출자에게 전달합니다. 이미 열린 추적 세션이 있다면 이 예제는 기존 상태를 보존하고 새 측정을 거절합니다.

```bash
python3 examples/python-advanced/memory-measurement/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 관찰할 할당이 생기기 전에 추적을 시작한다.
    2. 현재·최고·스냅샷 차이를 구분해서 읽는다.
    3. 결과를 비교하고 대상 구간과 입력 분포를 기록한다.
    4. 캐시의 키 분포와 보관 항목을 확인한다.
    5. 예외 뒤 추적을 종료하고 새 실행으로 복구한다.

!!! failure "가장 흔한 실수 3가지"
    - 최고 값을 전체 프로세스의 RSS로 해석
    - 콜드 실행과 웜 실행을 같은 표본처럼 비교
    - 처리 중간에 전체 값을 모으면서 스트리밍 메모리를 예상

이전 · [08강 실행 시간 측정과 프로파일링](timing-and-profiling.md) · 다음 · [10강 동시 문서 검사기](concurrent-document-checker.md)

## 더 읽기

- [tracemalloc · get_traced_memory](https://docs.python.org/3.12/library/tracemalloc.html#tracemalloc.get_traced_memory)
- [tracemalloc · reset_peak](https://docs.python.org/3.12/library/tracemalloc.html#tracemalloc.reset_peak)
- [tracemalloc · Snapshot.compare_to](https://docs.python.org/3.12/library/tracemalloc.html#tracemalloc.Snapshot.compare_to)
- [functools · lru_cache](https://docs.python.org/3.12/library/functools.html#functools.lru_cache)
- [time · perf_counter](https://docs.python.org/3.12/library/time.html#time.perf_counter)
