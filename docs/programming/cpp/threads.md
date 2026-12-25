# 26. 스레드

[25. Ranges](ranges.md)에서는 뷰가 참조하는 원본의 수명을 확인했다. 이번에는 알림 처리 도구에서 첫 묶음의 처리 건수를 받아 보고하고, 다음 두 묶음은 각각 다른 작업 스레드에서 집계한다. 마지막 보고에는 작업 완료를 기다리는 방법과 집계 중 공유 변수의 충돌을 막는 방법이 모두 필요하다.

## 학습 목표

- `std::thread::join()`과 C++20 `std::jthread`의 소멸자가 작업 완료를 기다리는 시점을 설명한다.
- 공유 상태를 `std::mutex`와 `std::lock_guard`로 보호한다.
- 값 캡처와 참조 캡처에서 작업이 사용하는 객체의 수명을 판단한다.
- 작업 스레드의 실행 순서가 달라져도 보고 순서와 결과가 일정한 이유를 설명한다.

## 핵심 개념

### 작업 완료를 기다리기

스레드는 프로그램 안의 실행 흐름이다. `std::thread worker(...)`를 생성하면 작업이 별도 스레드에서 실행된다. `worker.join()`은 작업이 끝날 때까지 기다리며, 그 완료는 성공한 `join()`의 반환과 동기화된다. 예제에서 작업이 `completed`에 쓴 값을 메인 스레드는 반환 뒤에 읽는다. 작업이 이미 끝났더라도 아직 `joinable()`인 `std::thread` 객체를 소멸시키면 `std::terminate()`가 호출된다. [N4861 [thread.thread.member]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.member) · [N4861 [thread.thread.destr]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.destr)

`std::jthread`는 여전히 `joinable()`이면 소멸할 때 `request_stop()`을 호출하고 이어서 `join()`한다. 중지 요청은 협력적이다. 작업이 토큰으로 요청을 확인하고 필요할 때 반환하는 방식이다. 예제의 `record`는 토큰을 받지 않으므로 정해진 횟수를 모두 처리하고 반환한다. [N4861 [thread.jthread.cons]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.cons) · [N4861 [thread.jthread.mem]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.mem)

작업 함수 밖으로 예외가 빠져나가면 `std::terminate()`가 호출되며, 스레드를 생성하는 쪽에서 생성자를 감싼 `catch`로는 해당 예외를 잡을 수 없다. [N4861 [thread.thread.constr]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.constr) · [N4861 [thread.jthread.cons]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.cons)

### 공유 갱신을 잠금으로 보호하기

`++total`은 값을 읽고 증가시켜 다시 저장한다. 두 스레드가 같은 메모리 위치에 대해 서로 순서가 보장되지 않는 접근을 하고, 그중 하나 이상이 쓰기이며 하나 이상이 비원자적이면 데이터 경쟁이 생긴다. C++에서 데이터 경쟁은 정의되지 않은 동작이다. 예제의 작업 스레드는 둘 다 같은 `total_mutex`를 잠근 상태에서만 `total`을 갱신한다. 이름을 붙여 선언한 `std::lock_guard lock(total_mutex)`가 생성될 때 잠그고, 루프 본체를 나갈 때 소멸하면서 해제한다. 이 방식은 [12강 RAII](raii.md)의 자원 관리 원리를 잠금에 적용한 것이다. 메인 스레드의 최종 읽기는 두 작업의 완료와 동기화된 뒤에 수행한다. [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races) · [N4861 [thread.mutex.requirements.mutex]](https://timsong-cpp.github.io/cppwp/n4861/thread.mutex.requirements.mutex) · [N4861 [thread.lock.guard]](https://timsong-cpp.github.io/cppwp/n4861/thread.lock.guard)

### 캡처한 객체의 수명을 확인하기

`[batch_size, &completed]`에서 작업은 `batch_size`의 복사본을 읽고 메인 스레드의 `completed`에 쓴다. 참조 캡처는 대상의 수명을 연장하지 않는다. `completed`는 `join()`을 지나 출력할 때까지 살아 있다. `record`가 참조하는 `total`과 `total_mutex`는 두 `jthread`가 들어 있는 블록 바깥에 선언했다. 두 작업이 끝나고 블록을 벗어난 뒤에도 이 객체들은 살아 있다. 복사 캡처로 포인터를 넘기는 경우에는 포인터 값만 복사되므로 가리키는 객체의 수명도 따로 확인한다. [N4861 [expr.prim.lambda.capture]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.lambda.capture)

## 실행 예제

출력 두 줄에서 어느 완료를 기다리는지 표시하고, 두 작업의 실행 순서가 바뀌면 합이 바뀌는지 예측한다.

```cpp
--8<-- "examples/cpp/26.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -pthread -Wall -Wextra -Werror -pedantic examples/cpp/26.cpp -o "$lab_dir/threads"
"$lab_dir/threads"
```

예상 출력

```text
--8<-- "examples/cpp/expected/26.txt"
```

1. `worker`가 `completed`에 `3`을 쓰고 끝난다. 메인 스레드는 `join()`에서 돌아온 뒤 첫 줄을 출력한다.
2. `first`와 `second`가 각각 3회와 5회 증가시킨다. 어느 쪽이 잠금을 먼저 얻든 잠금 안에서 증가가 총 8번 일어난다.
3. 블록을 나갈 때 `second`, `first` 순서로 소멸자가 실행된다. 메인 스레드는 두 작업이 모두 끝난 뒤 두 번째 줄을 출력한다.

## 시스템 및 CPU 관점

어느 작업이 먼저 실행되거나 잠금을 얻는지는 스케줄링과 실행 상황에 달려 있다. 선언의 역순으로 소멸자가 실행된다는 규칙도 작업 자체의 완료 순서를 정하지 않는다. 예제에서 출력 순서는 메인 스레드의 두 출력문이 정하고, 집계 값은 성공한 갱신 횟수가 정한다. 스레드를 만들고 잠금을 기다리는 데 드는 시간은 환경과 작업량에 따라 달라진다.

## 심화 교재

### 완료 대기와 접근 보호

두 작업을 모두 시작하고 나중에 합류하면 두 작업은 합류 전에도 같은 `total`에 접근할 수 있다. 그 구간의 접근은 뮤텍스가 보호한다. 반대로 같은 뮤텍스로 중간에 값을 읽으면 읽기 자체는 보호되지만 어느 작업이 몇 건 끝냈는지는 스케줄에 따라 달라진다. 최종값을 읽으려면 두 작업의 완료를 기다린다. [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races) · [N4861 [thread.jthread.mem]](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.mem)

작업에 필요한 뮤텍스를 합류하는 쪽이 쥔 채 `join()`을 호출하면 서로 기다리면서 교착 상태에 빠질 수 있다. [N4861 [thread.thread.member]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.member) · [N4861 [thread.mutex.requirements.mutex]](https://timsong-cpp.github.io/cppwp/n4861/thread.mutex.requirements.mutex)

ASan과 UBSan은 지원하는 메모리 오류와 정의되지 않은 동작을 실행 중에 검사한다. 데이터 경쟁의 동적 검사는 별도의 ThreadSanitizer(TSan)가 담당한다. 이 예제의 동기화는 각 공유 접근이 같은 잠금 안에 있거나 합류로 순서가 정해지는지 따라가며 확인할 수 있다. [Clang ThreadSanitizer 문서](https://clang.llvm.org/docs/ThreadSanitizer.html)

## 실습 및 해설

각 실습은 `cp examples/cpp/26.cpp "$lab_dir/threads-lab.cpp"`로 만든 새 사본에서 시작한다. 위 빌드 명령에서 입력 경로를 사본으로, 출력 경로를 `"$lab_dir/threads-lab"`로 바꾼다.

??? question "초급. 값으로 캡처한 입력 확인하기"
    1. `worker.join();` 바로 앞에 `batch_size = 7;`을 추가한다.
    2. 두 줄의 출력을 예측한 뒤 실행한다.

    ??? success "해설"
        출력은 두 줄 모두 원본과 같다. 람다는 생성될 때 저장한 값 3을 읽고, 대입문은 메인 스레드의 원래 객체만 변경한다.
        `batch_size`를 참조 캡처했다면 작업의 읽기와 메인 스레드의 변경이 동기화되지 않아 데이터 경쟁이 생길 수 있다.

??? question "중급. 첫 작업도 블록에서 합류하기"
    1. `completed` 선언 뒤에서 첫 번째 출력 앞까지의 스레드 생성과 합류 코드를 아래 블록으로 바꾼다.
    2. 출력문에 도달하기 전에 어느 객체가 소멸하는지 확인하고 실행한다.

    ```cpp
    {
        std::jthread worker([batch_size, &completed] {
            completed = batch_size;
        });
    }
    ```

    ??? success "해설"
        첫 줄은 여전히 `first batch: 3`이다. 블록이 끝날 때 `worker`가 소멸하면서 합류한다. 참조 대상인 `completed`는 바깥 범위에 있어서 출력 시점까지 살아 있다.

??? question "고급. 집계 입력을 바꾸고 반복 검증하기"
    1. `second(record, 5)`를 `second(record, 7)`로 바꾸고 사본을 빌드한다.
    2. 잠금 획득 순서와 별개로 예상되는 집계 값을 구한다. 아래 명령은 20회 실행해 매번 전체 출력을 비교하고 첫 실패에서 멈춘다.

    ```bash
    (
      printf '%s\n' 'first batch: 3' 'two batches: 10' > "$lab_dir/expected.txt" || exit 1
      for run in {1..20}; do
        "$lab_dir/threads-lab" > "$lab_dir/actual.txt" || exit 1
        diff -u "$lab_dir/expected.txt" "$lab_dir/actual.txt" || exit 1
      done
    )
    ```

    3. TSan을 지원하는 환경에서 잠금과 합류를 그대로 둔 사본을 별도로 빌드하고 실행한다.

    ```bash
    c++ -std=c++20 -pthread -g -O1 -fsanitize=thread "$lab_dir/threads-lab.cpp" -o "$lab_dir/threads-tsan"
    "$lab_dir/threads-tsan"
    ```

    ??? success "해설"
        모든 실행에서 3회와 7회의 증가가 반영되어 집계는 10이다. 두 스레드의 갱신은 같은 잠금으로 보호되고, 출력은 두 스레드가 모두 끝난 뒤에 일어난다. 비교가 성공하면 `diff`는 아무것도 출력하지 않는다.
        반복 비교는 관찰한 출력만 확인한다. TSan이 경쟁을 보고하지 않았다는 결과도 검사한 실행에 한정된다. 다른 실행에서도 안전한지 판단하려면 공유 접근을 보호하는 잠금과 합류 순서를 확인한다.

## 확인 퀴즈

??? question "Q1. 첫 출력 전에 join()을 호출하는 이유는 무엇인가?"
    `completed`에 값을 쓰는 흐름과 읽는 흐름을 찾자.

    ??? success "정답과 해설"
        작업의 쓰기가 끝난 뒤 메인 스레드의 읽기가 일어나도록 순서를 보장한다. 동기화 없이 읽으면 비원자적 쓰기와 데이터 경쟁이 생길 수 있다.

??? question "Q2. jthread의 소멸자가 중지를 요청하면 record는 덜 실행될 수 있는가?"
    `record`가 중지 토큰을 받는지 확인하자.

    ??? success "정답과 해설"
        이 함수는 중지 요청을 읽지 않고 지정된 횟수를 모두 처리한다. 소멸자는 합류를 통해 완료를 기다린다.

??? question "Q3. 두 작업이 각자 서로 다른 뮤텍스를 잠그면 total이 보호되는가?"
    두 잠금을 동시에 획득할 수 있는지 생각하자.

    ??? success "정답과 해설"
        별개 뮤텍스는 서로 다른 작업의 접근을 순서 짓지 못한다. 예제에서는 두 작업이 같은 뮤텍스를 사용해 한 번에 하나의 갱신을 허용한다.

??? question "Q4. 참조로 캡처한 객체는 언제까지 살아 있어야 하는가?"
    캡처된 참조를 마지막으로 누가 언제 사용하는지 확인하자.

    ??? success "정답과 해설"
        작업이 그 객체에 접근하는 동안 대상이 살아 있어야 한다. 예제에서는 대상의 범위 안에서 합류를 마친다.

??? question "Q5. 두 번째로 만든 작업이 먼저 끝나도 두 줄이 같은 순서로 나오는 이유는 무엇인가?"
    집계를 계산하는 위치와 출력하는 위치를 각각 확인하자.

    ??? success "정답과 해설"
        출력은 메인 스레드가 각 완료 대기 뒤에 정해진 순서로 한다. 집계는 뮤텍스로 보호되는 증가 횟수의 합이므로 작업 완료 순서와 관계없이 8이다.

[27. Atomics (초안)](atomics.md)에서는 공유 값에 대한 연산 자체를 원자적으로 수행하는 방법을 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [thread.thread.member] — thread의 join](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.member)
- [N4861 [thread.jthread.cons] — jthread의 생성과 소멸](https://timsong-cpp.github.io/cppwp/n4861/thread.jthread.cons)
- [N4861 [thread.lock.guard] — 범위에 따른 잠금 관리](https://timsong-cpp.github.io/cppwp/n4861/thread.lock.guard)
- [N4861 [intro.races] — 동기화와 데이터 경쟁](https://timsong-cpp.github.io/cppwp/n4861/intro.races)
