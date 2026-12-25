# 28. 메모리 모델

[27. Atomics](atomics.md)에서는 `relaxed` 카운터를 갱신하고 `join` 뒤 최종 합을 읽었다. 이번에는 생산자가 일반 객체에 작업 결과를 쓰고 소비자가 생산자의 종료를 기다리지 않고 그 결과를 받는다.

## 학습 목표

- 일반 메모리의 충돌하는 접근에 필요한 happens-before 관계를 찾는다.
- acquire 읽기가 실제로 어떤 release 쓰기의 값을 받았는지 확인한다.
- 원자 상태의 대기와 결과의 안전한 공개에 쓰는 연산을 구분한다.
- 성공·실패 모두 소비자를 깨우고, 스레드가 빌린 객체의 수명을 보장한다.

## 핵심 개념

### 값의 출처로 동기화 판단하기

두 스레드가 같은 메모리 위치에 접근하고 그중 하나가 수정할 때 두 접근은 충돌한다. 적어도 하나가 비원자적이고 어느 쪽도 다른 쪽보다 happens-before가 아니면 데이터 경쟁이며 프로그램의 동작은 정의되지 않는다. `Result`의 각 필드를 안전하게 읽으려면 생산자의 쓰기와 소비자의 읽기를 순서로 연결해야 한다. [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races)

예제에서 연결점은 `state`다. 같은 원자 객체에서 acquire 읽기가 release 쓰기가 저장한 값을 읽으면 그 쓰기는 읽기와 synchronizes-with 관계를 맺는다. 아직 초기값 `pending`을 읽는 acquire 호출에는 그 후에 실행될 release 저장과의 연결이 생기지 않는다. C++20에서는 release sequence를 통해 이어지는 경우도 있지만, 이 예제에서 상태를 바꾸는 쓰기는 생산자의 release 저장 한 번뿐이다. [N4861 [atomics.order]](https://timsong-cpp.github.io/cppwp/n4861/atomics.order)

| 성공 경로 | 다음 동작과의 관계 |
|---|---|
| 생산자가 `published`의 두 필드를 쓴다 | release 저장보다 sequenced-before |
| 생산자가 `state`에 `ready`를 release로 저장한다 | 그 값을 읽은 acquire load와 synchronizes-with |
| 소비자의 acquire load가 그 `ready`를 읽는다 | 소비자의 `published` 읽기보다 sequenced-before |
| 소비자가 `published`를 `received`에 복사한다 | 소비자 완료보다 sequenced-before |

첫 세 관계를 이어 보면 생산자의 일반 메모리 쓰기가 소비자의 일반 메모리 읽기보다 happens-before다. 소비자가 남긴 `received`와 `observed`는 메인 스레드에서 소비자의 `join`이 반환된 뒤 읽는다. 생산자와 소비자 사이의 공개와 소비자에서 메인으로의 결과 전달에는 각각 다른 동기화 관계가 쓰인다. [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races) · [N4861 [thread.jthread.mem]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.mem)

## 실행 예제

유효한 입력과 거절된 입력에서 상태와 출력이 어떻게 달라지는지 예측한다. 각 호출은 새 상태에서 시작하고 메인 스레드만 출력한다.

```cpp
--8<-- "examples/cpp/28.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -pthread -Wall -Wextra -Werror -pedantic examples/cpp/28.cpp -o "$lab_dir/publication"
"$lab_dir/publication"
```

예상 출력

```text
--8<-- "examples/cpp/expected/28.txt"
```

유효한 입력이면 생산자가 두 필드를 쓰고 `ready`를 저장한다. 잘못된 입력은 작업 실패를 재현하는 값이다. 이때 생산자는 결과 작성을 건너뛰고 `failed`를 저장한다. 이 작업 실패는 상태와 표준 출력으로 표현하며 프로그램은 정상 종료한다. 스레드 생성 실패는 별도의 `std::system_error` 경로로 처리한다. 성공과 작업 실패 모두 release 저장 뒤 `notify_one()`을 호출하고, 소비자는 `ready`에서만 결과를 읽는다.

## 시스템 및 CPU 관점

`wait`는 값이 변할 때까지 라이브러리가 스레드를 막아 둘 수 있게 한다. 사용자 코드에서 `load`를 계속 호출할 필요가 없다. CPU 명령과 대기 구현은 대상과 라이브러리에 따라 달라진다. 언어 수준의 공개를 설명할 때는 캐시나 특정 실행에서 관찰한 출력 대신 어떤 읽기가 어느 쓰기에서 값을 얻는지 추적한다. [N4861 [atomics.wait]](https://timsong-cpp.github.io/cppwp/n4861/atomics.wait)

## 심화 교재

### 대기와 공개를 따로 추적하기

1. `wait(pending, relaxed)`는 내부 읽기가 `pending` 이외의 값을 확인하고 나서 반환한다. 이미 상태가 바뀌었다면 알림을 다시 받을 때까지 기다릴 필요 없이 반환할 수 있다.
2. 그 내부 읽기는 다음 acquire load보다 sequenced-before다. 읽기-읽기 일관성에 따라 뒤의 load는 내부 읽기가 본 저장 또는 수정 순서에서 더 뒤의 저장을 읽는다. 이 예제의 최종 상태는 단 한 번 저장되므로 둘은 같은 `ready` 또는 `failed` 저장의 값을 읽는다.
3. `notify_one`은 대기 중인 스레드를 깨울 수 있다. 결과의 공개 관계를 만드는 것은 release 저장과 그 값을 읽은 acquire load다. 상태를 `pending`으로 되돌리는 재사용 프로토콜에는 이 예제의 한 번뿐인 전이 가정을 적용할 수 없다.

[N4861 [atomics.types.generic] — atomic<T>::wait](https://timsong-cpp.github.io/cppwp/n4861/atomics.types.generic) · [N4861 [atomics.wait] — 통지와 값 변경](https://timsong-cpp.github.io/cppwp/n4861/atomics.wait) · [N4861 [intro.races] — 읽기-읽기 일관성](https://timsong-cpp.github.io/cppwp/n4861/intro.races)

### 스레드 생성 실패와 객체 수명

두 스레드가 빌리는 객체를 먼저 선언하고 생산자를 먼저 생성한다. 생산자 생성이 실패하면 소비자를 시작하지 않는다. 소비자 생성이 실패하면 `std::system_error`가 `main`의 처리기로 전파된다. 처리기에 들어가기 전에 스택을 되감으므로 이미 생성된 생산자 `jthread`가 파괴되면서 `join`한다. 생산자는 소비자에게서 받아야 할 응답이 없고 저장과 통지를 마친 뒤 종료하므로 이 정리에 순환 대기가 생기지 않는다. 공유 객체는 스레드 정리가 끝난 뒤 파괴된다. `main`은 표준 오류에 진단을 쓰고 `EXIT_FAILURE`를 반환한다. 일치하는 처리기가 없으면 `std::terminate`가 호출되며, 호출 전에 스택을 되감는지는 구현 정의다. [N4861 [thread.jthread.cons]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.cons) · [N4861 [except.handle]](https://timsong-cpp.github.io/cppwp/n4861/except.handle)

## 실습 및 해설

각 실습은 `cp examples/cpp/28.cpp "$lab_dir/publication-lab.cpp"`로 만든 새 사본에서 시작한다. 앞의 빌드 명령에서 소스 경로를 사본으로 바꾼다.

??? question "초급. 작업 실패를 연달아 주입하기"
    `main`의 두 호출에 모두 `false`를 전달하고 출력 순서를 예측한 뒤 실행한다.

    ??? success "해설"
        `publication failed`가 두 줄 나온다. 매 호출에서 생산자가 `failed`를 저장하고 통지하므로 소비자는 결과를 건드리지 않고 종료한다.

??? question "중급. 생산자를 시작하기 전에 상태를 읽기"
    `publisher` 선언 직전에 아래 코드를 추가하고 두 번의 호출에서 관찰하는 값을 예측한다.

    ```cpp
    if (state.load(std::memory_order_acquire) == State::pending) {
        std::cout << "before publication: pending\n";
    }
    ```

    ??? success "해설"
        각 결과 줄 바로 앞에 `before publication: pending`이 나온다. 첫 acquire는 초기값을 읽는다. 뒤에서 소비자가 최종 상태를 읽는 acquire가 공개를 이어 준다.

??? question "고급. acquire를 wait로 옮기기"
    `wait`의 순서를 `acquire`로 바꾸고, 바로 다음 `load`의 순서를 `relaxed`로 바꾼다. 출력과 결과 읽기의 happens-before 경로를 확인한다.

    ??? success "해설"
        출력은 원본과 같다. 이번에는 `wait` 안에서 최종 상태를 실제로 읽는 acquire가 release 저장과 동기화한다. 뒤의 relaxed load는 읽기-읽기 일관성으로 그 최종 상태를 읽고 분기를 선택한다.

## 확인 퀴즈

??? question "Q1. 먼저 실행한 acquire load가 pending을 읽었다면 published를 읽을 수 있는가?"
    ??? success "정답과 해설"
        초기값을 읽은 호출과 생산자의 release 저장 사이에는 공개를 위한 동기화 관계가 생기지 않는다. 예제에서는 `ready`를 관찰한 경로에서만 `published`를 읽는다.

??? question "Q2. 실패 경로에도 상태 저장과 notify_one을 두는 이유는 무엇인가?"
    ??? success "정답과 해설"
        소비자가 성공과 실패 중 어느 결과가 나왔는지 확인하고 종료해야 한다. 실패에서도 `pending`을 벗어나며, 막혀 있는 소비자를 깨울 수 있다.

??? question "Q3. 원본의 acquire load를 relaxed로 바꾸면 어떤 연결이 사라지는가?"
    ??? success "정답과 해설"
        `wait`도 relaxed인 원본에서는 release 저장과 소비자 읽기를 잇는 synchronizes-with가 사라진다. 결과를 읽는 경로에서 일반 객체의 쓰기와 읽기 사이에 데이터 경쟁이 생길 수 있다. 이 변경은 관계만 분석한다.

??? question "Q4. 메인에서 호출하는 publisher.join이 소비자의 결과 읽기를 보호하는가?"
    ??? success "정답과 해설"
        생산자의 종료는 메인에서 호출한 해당 `join`의 반환과 동기화한다. 소비자의 `published` 읽기는 release/acquire 경로로 보호되고, 메인의 `received` 읽기는 `consumer.join()`으로 보호된다.

??? question "Q5. 소비자 생성에 실패하면 생산자는 언제 합류하는가?"
    ??? success "정답과 해설"
        생산자는 소비자의 응답을 기다리지 않고 최종 상태를 저장한 뒤 종료한다. `main`의 처리기로 전파되는 동안 스택을 되감고, 생산자 `jthread`의 소멸자가 합류를 마친 뒤 처리기가 진단을 출력한다. 일치하는 처리기가 없으면 `std::terminate` 전에 스택을 되감을지는 구현 정의다. [N4861 [except.handle]](https://timsong-cpp.github.io/cppwp/n4861/except.handle)

[29. 최적화](optimization.md)에서는 정의된 동작의 범위 안에서 컴파일러가 바꿀 수 있는 실행을 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [intro.races] — happens-before와 데이터 경쟁](https://timsong-cpp.github.io/cppwp/n4861/intro.races)
- [N4861 [atomics.order] — release 및 acquire 동기화](https://timsong-cpp.github.io/cppwp/n4861/atomics.order)
- [N4861 [atomics.wait] — 원자 상태의 대기와 통지](https://timsong-cpp.github.io/cppwp/n4861/atomics.wait)
