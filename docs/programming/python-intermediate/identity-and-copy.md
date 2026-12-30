# 01. 객체 동일성·가변성·복사

예상 소요 35분 · 선행 지식 Python 입문 05~08강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    같은 값을 가진 객체도 따로 편집할 수 있지만, 같은 객체를 가리키는 경로에서는 한쪽의 변경이 다른 쪽에서도 보입니다.

## 이번 강의의 목표

- 동일성 비교와 값 비교의 결과를 각각 예측한다.
- 컨테이너가 공유하는 가변 객체를 찾아 변경 범위를 설명한다.
- 필요한 독립성에 따라 얕은 복사, 부분 복사, 깊은 복사를 선택한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
rows = {"today": ["draft"]}
other = rows.copy()
other["today"].append("review")
print(other is rows, other == rows, rows["today"])
```

두 딕셔너리가 다른 객체라면 원본의 목록도 그대로일까요?

## 이론 1. 이름과 경로가 가리키는 객체

입문에서 대입이 이름을 객체에 연결한다는 점을 봤습니다. 객체는 동일성(identity), 타입, 값을 가집니다. 두 경로가 같은 객체에 도달하는지는 `is`로, 두 객체가 그 타입의 비교 규칙에 따라 같은 값인지 알아보려면 `==`로 확인합니다. `a = [2]`와 `b = [2]`로 만든 두 리스트는 원소가 같아서 `a == b`는 참이고, 별도로 만들어져 `a is b`는 거짓입니다. `c = a`로 연결하면 `c is a`는 참입니다.

`id(a)`는 객체가 살아 있는 동안 일정하고 그동안 다른 살아 있는 객체와 구분됩니다. 객체가 사라진 다음엔 정수 ID가 재사용될 수 있습니다. CPython에서는 이 값이 주소이지만, 주소라는 해석은 파이썬 구현 전체의 약속이 아닙니다.

!!! warning "흔한 오해"
    정수나 문자열 리터럴에 `is`를 적용한 실험은 값 비교 규칙을 알려주지 않습니다. 불변 객체는 구현이 재사용할 수 있으므로 값 비교에는 `==`를 사용합니다.

## 이론 2. 컨테이너의 변경과 원소의 변경

리스트와 딕셔너리는 객체를 참조하는 자리와 그 구성을 바꿀 수 있습니다. 튜플은 각 자리가 참조하는 객체를 바꿀 수 없지만, 그 자리가 가리키는 리스트는 가변입니다. 예컨대 `pair = (["draft"],)`에서 `pair[0].append("review")`는 내부 리스트를 바꿉니다. `pair[0] = []`를 실행하면 튜플의 자리를 바꾸려 하므로 `TypeError`가 납니다.

같은 데이터를 읽는 두 코드가 서로에게 변경을 보여 주는 경우도 있습니다. 호출자가 준 리스트를 건드리면 안 되는 함수라면, 쓰기가 일어나는 경로를 따라 어디가 공유되는지 먼저 확인하세요.

!!! warning "흔한 오해"
    바깥 객체의 불변성만 보고 중첩된 목록도 바뀌지 않는다고 판단하기 쉽습니다. 슬롯 교체와 슬롯이 가리키는 객체의 변경을 따로 추적하세요.

## 이론 3. 복사의 경계와 공유 관계

얕은 복사는 바깥 컨테이너를 새로 만들고 내부 참조를 옮깁니다. 예측 문제의 출력은 `False True ['draft', 'review']`입니다. 별개의 딕셔너리가 동일한 리스트를 가리키므로 양쪽의 값도 계속 같습니다. 편집할 리스트가 하나라면 그 자리만 새 리스트로 바꾸고 편집할 수 있습니다.

`copy.deepcopy`는 중첩 구조를 재귀적으로 복사하고, 한 번 만난 객체를 메모에 기록해 순환을 처리합니다. 원본의 두 키가 동일한 리스트를 가리키면 일반적인 딕셔너리·리스트 사본에서도 두 키는 하나의 복제된 리스트를 공유합니다. 외부 자원이나 사용자 정의 객체가 들어 있다면 해당 타입의 복사 지원과 규약을 확인해야 합니다.

!!! warning "흔한 오해"
    깊은 복사가 경로마다 별도의 객체를 만든다고 가정하면 사본 내부에서 공유하던 상태를 놓칩니다. 특정 위치만 독립시켜야 하면 그 위치를 명시적으로 복사하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-intermediate/identity-and-copy/demo.py
```

```python
--8<-- "examples/python-intermediate/identity-and-copy/demo.py"
```

```text
--8<-- "examples/python-intermediate/identity-and-copy/demo.expected"
```

얕은 복사본에서 첫 편집을 하면 원본에도 `doing`이 들어갑니다. 복구 예제는 편집본의 리스트만 분리한 뒤 `done`을 추가합니다. 이미 공유 상태에 반영된 `doing`은 그대로 남습니다. 원본을 처음부터 보존하려면 수정하기 전에 분리하거나 미리 만든 스냅샷으로 필요한 상태를 복원해야 합니다.

## 직접 해 보기

```bash
python3 examples/python-intermediate/identity-and-copy/practice_starter.py
```

```python
--8<-- "examples/python-intermediate/identity-and-copy/practice_starter.py"
```

### 실습 1. 바깥 매핑 분리

매핑을 얕게 복사하고 원본과 사본의 동일성, 두 `left` 목록의 동일성을 차례로 출력하세요.

??? success "해설"
    `False True`입니다. 첫 번째 비교는 두 매핑을, 두 번째는 공유된 한 목록을 검사합니다.

### 실습 2. 한 갈래만 독립 편집

사본의 `left`에만 `review`를 추가하세요. 원본의 `left`와 사본의 `right`는 기존 목록을 유지해야 합니다.

??? success "해설"
    사본의 `left`를 `labels.copy()`로 교체한 뒤 추가하면 `left`는 사본에서만 늘어납니다. `right`는 기존 공유를 유지합니다.

### 실습 3. 공유 관계까지 복사

원본을 깊게 복사하고 사본의 `right`를 편집하세요. 사본의 두 키와 원본 목록이 각각 무엇을 가리키는지 확인하세요.

??? success "해설"
    사본의 두 키는 하나의 새 목록을 공유합니다. 그래서 사본의 `right`를 편집하면 사본의 `left`에도 보이지만 원본 목록은 그대로입니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-intermediate/identity-and-copy/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-intermediate/identity-and-copy/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-intermediate/identity-and-copy/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. `first = [2]`, `second = [2]`의 값과 동일성을 비교하면?"
    ??? success "정답과 해설"
        `first == second`는 참이고 `first is second`는 거짓입니다. 각 리스트 표현식이 동일한 원소를 담은 새 리스트를 만듭니다.

??? question "Q2. 리스트를 담은 튜플에서 목록에 추가하거나 튜플의 자리를 교체하면?"
    ??? success "정답과 해설"
        목록에 추가하면 성공합니다. 튜플의 자리를 교체하면 `TypeError`입니다. 변경을 요청하는 객체가 서로 다릅니다.

??? question "Q3. 딕셔너리를 얕게 복사하고 사본에서 공유 목록에 값을 추가하면?"
    ??? success "정답과 해설"
        원본 딕셔너리로 조회한 목록에도 값이 보입니다. 두 키가 동일한 목록으로 이어집니다.

??? question "Q4. 얕은 사본에서 목록 하나만 안전하게 편집하려면?"
    ??? success "정답과 해설"
        해당 키가 가리키는 목록을 복사해서 그 키에 연결한 다음 편집합니다. 예제의 목록은 불변 값만 원소로 가집니다.

??? question "Q5. 동일한 리스트를 두 번 담은 리스트를 깊게 복사하면?"
    ??? success "정답과 해설"
        사본의 두 자리는 하나의 새 리스트를 참조합니다. 복사 과정에서 한 번 방문한 원본 객체의 사본을 재사용합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 대입하면 대상 이름이 객체를 가리킨다.
    2. 값을 비교할 때에는 `==`를 쓴다.
    3. 튜플의 자리는 고정되며 그 안의 리스트는 가변일 수 있다.
    4. 얕은 복사에서는 내부 참조가 유지된다.
    5. 깊은 복사에서는 메모로 중복 방문을 처리한다.

!!! failure "가장 흔한 실수 3가지"
    - 리터럴이 동일 객체로 재사용된다는 가정
    - 얕은 복사 뒤에 내부 목록을 바로 수정
    - 나중에 복사하면 앞서 생긴 변경까지 되돌아간다는 가정

다음은 [02. 함수 인자 설계와 가변 기본값](parameter-design.md)입니다. 호출 사이에 공유되는 객체를 추적합니다.

## 더 읽기

- [파이썬 데이터 모델 · 객체·값·타입](https://docs.python.org/3.12/reference/datamodel.html#objects-values-and-types)
- [표준 라이브러리 · copy](https://docs.python.org/3.12/library/copy.html)
