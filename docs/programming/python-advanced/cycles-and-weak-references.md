# 03. 참조·순환·약한 참조

예상 소요 50분 · 선행 지식 중급 08·10·11·15강, 심화 02강 · 확인한 버전 Python 3.12, 3.13, 3.14

!!! abstract "이 강의의 핵심 한 줄"
    참조의 방향은 객체가 살아 있는 조건을 정하고, `with`와 `ExitStack`은 열린 자원을 닫는 경계를 정합니다.

## 이번 강의의 목표

- 강한 참조의 순환과 외부에서 여전히 도달 가능한 상태를 구분한다.
- 약한 참조의 결과를 한 번 읽고 대상 유무에 따라 처리한다.
- 여러 자원 중 일부만 얻은 경우에도 앞서 얻은 자원을 닫는다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
class Node: pass
parent, child = Node(), Node()
parent.child = child
child.parent = parent
del child
print(parent.child.parent is parent)
```

이름 `child`를 지우면 `parent.child`가 가리키던 객체도 없어질까요?

## 이론 1. 이름을 지우는 연산과 순환을 수거하는 과정

리스트 항목이나 객체의 속성도 강한 참조를 가질 수 있습니다. 예측 코드의 `del child`는 이름만 지우므로 `parent.child.parent is parent`는 `True`입니다. 부모와 자식이 순환을 이루고 있으며 바깥의 `parent`에서 계속 도달할 수 있습니다.

바깥의 강한 참조가 모두 사라지면 같은 순환도 도달 불가능해질 수 있습니다. CPython은 참조 카운팅을 쓰고 순환 수거기로 이를 보완합니다. 도달 불가능한 순환 내부의 참조만으로도 서로의 참조 수가 남을 수 있기 때문입니다. 자동 수거가 어느 줄 직후에 일어나는지는 프로그램의 계약에 넣지 않습니다. 디버깅 중 수거를 유도하는 `gc.collect()`와 파일을 제때 닫는 프로그램 경계는 별개의 일입니다.

!!! warning "흔한 오해"
    `del session`은 이름에 대한 삭제입니다. 같은 객체를 목록, 콜백, 다른 속성이 붙들고 있는지도 확인하세요.

## 이론 2. 소유권을 늘리지 않는 약한 연결

검사 세션이 지적 사항을 보관하고, 지적 사항은 세션을 찾아가는 기능만 필요하다고 가정합니다. `scan.findings`에는 강한 참조를 두고, 역방향에는 `weakref.ref(scan)`을 저장할 수 있습니다. `owner = scan_ref()`에서 대상이 있으면 객체를 받아 이 사용 범위 동안 강하게 참조합니다. 대상이 이미 수거됐다면 `None`을 얻으므로 사용 전에 분기합니다. 같은 ref를 검사할 때와 실제 사용할 때 따로 호출하면 사이에 상태가 달라질 수 있습니다.

`WeakValueDictionary`는 값의 수명을 소유자가 정해야 하는 조회용 레지스트리에 쓸 수 있습니다. 값이 수거되면 해당 항목이 제거됩니다. 등록을 명시적으로 삭제하는 경로로도 없는 값을 처리하는 코드를 검사할 수 있습니다. 모든 타입이 약한 참조를 지원하는 것은 아닙니다. 일반 사용자 정의 인스턴스는 지원하지만 내장 `list` 인스턴스는 `weakref.ref`에 전달하면 `TypeError`를 냅니다.

!!! warning "흔한 오해"
    약한 참조는 대상의 정리 일정을 지정하지 않습니다. 레지스트리에서 사라지는 순간이 중요하다면 명시적인 등록 해제 정책을 정하세요.

## 이론 3. 열기에 성공한 자원부터 정리 등록하기

[중급 10강의 컨텍스트 매니저](../python-intermediate/context-managers.md)와 [15강의 CLI](../python-intermediate/document-check-cli.md)는 입력을 읽는 경계를 다룹니다. 스트림을 직접 연다면 `with` 안에서 읽고 닫기 책임도 그 범위에 둡니다. 컨텍스트 진입에 성공하면 본문에서 예외가 나거나 정상 종료할 때 출구가 호출됩니다. 파일 객체를 다른 객체에 저장해도 닫힌 파일은 계속 닫힌 상태입니다.

여러 스트림을 열어야 하는 실습에서는 `stack.enter_context(opener(name))`으로 각 성공적인 진입을 등록합니다. 두 번째 열기에서 실패하면 스택이 먼저 등록한 스트림을 정리한 뒤 예외가 바깥으로 전달됩니다. 등록된 정리는 역순으로 실행됩니다. 어떤 컨텍스트 매니저의 `__enter__` 자체가 중간에 실패한다면 진입 중 획득한 그 자원은 해당 구현이 정리할 책임이 있습니다. `with`를 제공하지 않는 자원은 획득 뒤 `try`와 `finally` 또는 `contextlib.closing`을 사용할 수 있습니다.

!!! warning "흔한 오해"
    `__del__`이나 약한 참조 콜백을 닫기 기한으로 삼으면 예외가 난 호출 경계에서 자원이 정리됐는지 확인하기 어렵습니다. 정리 시점은 컨텍스트를 빠져나오는 코드로 드러내세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/run-intro.md"

```bash
python3 examples/python-advanced/cycles-and-weak-references/demo.py
```

```python
--8<-- "examples/python-advanced/cycles-and-weak-references/demo.py"
```

```text
--8<-- "examples/python-advanced/cycles-and-weak-references/demo.expected"
```

세션과 지적 사항은 살아 있습니다. 예제는 세션에 남아 있는 스트림 객체의 `closed`를 읽어 예외가 전파된 뒤 닫혔음을 확인합니다. 임시 파일 대신 메모리 스트림으로 닫기 계약을 재현합니다.

## 직접 해 보기

```bash
python3 examples/python-advanced/cycles-and-weak-references/practice_starter.py
```

```python
--8<-- "examples/python-advanced/cycles-and-weak-references/practice_starter.py"
```

### 실습 1. 조회용 약한 레지스트리 만들기

`remember`에 세션을 등록하고, 호출자가 `session`을 유지하는 동안 같은 객체를 조회하는지 확인하세요.

??? success "해설"
    `WeakValueDictionary`는 값을 약하게 참조합니다. 실습에서 `session` 지역 이름이 값을 유지하므로 조회한 객체를 `is`로 비교할 수 있습니다.

### 실습 2. 등록이 없는 경우 처리하기

`find_session`에서 현재 값을 한 번 읽으세요. 등록을 명시적으로 지운 뒤 `LookupError`로 세션 부재를 알리세요.

??? success "해설"
    `registry.get(name)`으로 읽어서 `None` 여부를 검사합니다. 항목을 명시적으로 제거하면 수거 시점과 관계없이 부재 경로를 재현할 수 있습니다.

### 실습 3. 열기 실패 뒤 정리하고 재시도하기

`read_documents`에서 스트림을 순서대로 여세요. 두 번째 열기에 실패하는 가짜 opener를 넣어 첫 스트림의 `closed`를 확인한 뒤, 새 스트림으로 두 문서를 읽으세요.

??? success "해설"
    `ExitStack`을 `with`로 사용해 성공한 진입을 즉시 맡깁니다. 실패가 호출자에게 전달될 때 첫 스트림은 이미 닫혔으며 재시도는 새 스트림을 받아 실행합니다.

??? example "전체 답안과 기대 출력"
    ```bash
    python3 examples/python-advanced/cycles-and-weak-references/practice_solution.py
    ```

    ```python
    --8<-- "examples/python-advanced/cycles-and-weak-references/practice_solution.py"
    ```

    ```text
    --8<-- "examples/python-advanced/cycles-and-weak-references/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. parent.child가 남아 있을 때 del child 뒤에도 자식에 접근할 수 있나요?"
    ??? success "정답과 해설"
        가능합니다. 이름 하나를 삭제해도 부모의 강한 참조를 통해 자식에 도달할 수 있습니다.

??? question "Q2. ref()로 얻은 대상을 변수에 저장하면 그 변수는 어떤 참조인가요?"
    ??? success "정답과 해설"
        대상이 살아 있으면 객체 자체를 담는 강한 참조입니다. `ref()`를 한 번 호출해 값을 사용하거나 `None`을 처리하세요.

??? question "Q3. 약한 레지스트리에서 키를 직접 지우면 세션에 어떤 변화가 있나요?"
    ??? success "정답과 해설"
        그 키로 하는 조회는 실패합니다. 예제에서 세션은 별도의 강한 참조를 가진 상태라 계속 접근할 수 있습니다.

??? question "Q4. Linked와 Tagged 순으로 상속할 때 Linked 메서드의 super()는 어디를 찾나요?"
    ??? success "정답과 해설"
        실습 확인 코드의 MRO에서 `Linked` 다음의 `Tagged.owner`를 찾아 부모에 대한 약한 참조를 읽습니다.

??? question "Q5. with 본문에서 예외가 났는데 스트림을 가리키는 이름이 남아 있으면 어떻습니까?"
    ??? success "정답과 해설"
        예제의 스트림은 `with`의 출구에서 닫히고 원래 예외는 전파됩니다. 바깥에서 스트림의 `closed`로 확인할 수 있습니다.

```bash
python3 examples/python-advanced/cycles-and-weak-references/quiz_check.py
```

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 이름을 삭제해도 다른 강한 참조가 남아 있을 수 있다.
    2. 순환의 수거 가능성과 실제 수거 시점을 구분한다.
    3. 약한 참조를 읽어 얻은 값은 한 번 보관하고 누락에 대비한다.
    4. 열기 성공 직후 자원 정리를 등록한다.
    5. 예외 직후의 `closed`로 정리 경계를 검증한다.

!!! failure "가장 흔한 실수 3가지"
    - 수거가 특정 문장 직후에 일어난다고 가정
    - 약한 참조를 검사와 사용에서 따로 호출
    - 모든 자원을 연 뒤에야 정리 경계를 설정

다음 강의는 기다리는 동안 다른 작업이 진행되는 [04. 코루틴과 이벤트 루프](coroutines-and-event-loop.md)입니다.

## 더 읽기

- [언어 레퍼런스 · 객체의 수명](https://docs.python.org/3.12/reference/datamodel.html#objects-values-and-types)
- [표준 라이브러리 · gc](https://docs.python.org/3.12/library/gc.html)
- [표준 라이브러리 · weakref](https://docs.python.org/3.12/library/weakref.html)
- [표준 라이브러리 · ExitStack](https://docs.python.org/3.12/library/contextlib.html#contextlib.ExitStack)
