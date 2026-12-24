# 24. 예외

[23. 람다](lambdas.md)에서는 호출할 동작을 함수 객체로 표현했다. 이번에는 호출 도중 실패했을 때 제어가 어디로 이동하며, 호출자가 어떤 상태를 관찰할 수 있는지 살펴본다. [12. RAII](raii.md)에서 배운 수명 관리를 이용해 실패한 작업의 임시 저장소를 정리한다.

## 학습 목표

- `throw`에서 `catch`로 제어가 이동할 때 자동 객체의 소멸과 데이터의 변경을 구분한다.
- 실패를 주입해 기본 보장과 강한 보장의 차이를 관찰한다.
- 변경을 확정하는 `swap`의 무예외 보장과 함수 전체의 예외 보장을 따로 판단한다.

## 핵심 개념

### 예외 전파와 RAII

`throw`를 실행하면 적합한 처리기를 찾는다. 이 예제처럼 바깥의 `catch`로 전파되는 동안, 빠져나오는 범위에서 생성이 끝난 자동 객체는 생성 완료의 역순으로 소멸한다. 이 과정을 **스택 풀기(stack unwinding)**라고 한다. `std::vector<int>`는 소멸할 때 자기 저장소를 정리한다. `catch (const std::exception& error)`는 파생 예외를 복사하거나 잘라 내지 않고 받아 `what()`을 호출할 수 있다. [N4861 [except.ctor]](https://timsong-cpp.github.io/cppwp/n4861/except.ctor) · [N4861 [except.handle]](https://timsong-cpp.github.io/cppwp/n4861/except.handle)

RAII는 소유하는 자원을 수명에 맞춰 해제한다. 이미 살아 있는 호출자의 로그에 기록한 값은 별도로 다뤄야 한다. 예제의 직접 변경은 첫 삽입 직후 실패하면 그 삽입이 남는다. 임시 복사본을 쓰는 버전에서는 실패가 가능한 작업을 복사본에만 적용하고, 모두 성공하면 `swap`으로 결과를 확정한다. 중간에 실패하면 복사본만 소멸하고 원본은 처음 상태를 유지한다.

### 작업의 예외 보장

| 보장 | 예외가 발생했을 때의 계약 | 예제에서의 적용 |
|---|---|---|
| 기본 | 자원이 누수되지 않고 불변식이 유지된다. 값은 바뀌었을 수 있다. | `append_pair`에서 기존 로그와 추가한 양수 ID는 유효하다. 첫 삽입 후 예외가 발생하면 `10 20`이 남는다. |
| 강한 | 실패하면 계약 범위에서 호출 전의 관찰 가능한 상태를 유지한다. | `append_pair_staged`의 복사나 삽입이 실패하면 원본 로그는 `10`이다. |
| 무예외 | 계약을 지키는 호출에서 예외가 밖으로 전파되지 않는다. | 기본 할당자를 쓰는 이 `Log`의 멤버 `swap`에 적용된다. 복사와 삽입까지 포함한 함수는 예외를 전파할 수 있다. |

여기서 로그의 불변식은 벡터가 유효하고 모든 ID가 양수라는 것이다. 업무 규칙으로 두 ID가 언제나 함께 있어야 한다면, 직접 변경에서 남은 `20`은 그 규칙을 어기므로 그 계약의 기본 보장도 충족하지 못한다. [Boost 예외 안전성 안내](https://www.boost.org/doc/user-guide/exception-safety.html)

## 실행 예제

출력하기 전에 두 구현에서 실패 직전 어느 벡터에 `20`이 들어 있는지 표시해 보자.

```cpp
--8<-- "examples/cpp/24.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/24.cpp -o "$lab_dir/cpp24"
"$lab_dir/cpp24"
```

예상 출력

```text
--8<-- "examples/cpp/expected/24.txt"
```

## 시스템 및 CPU 관점

임시 벡터를 만들면 원본 크기에 비례하는 복사와 추가 저장소가 필요하다. 이 예제의 `swap` 자체는 원소를 하나씩 옮기지 않고 벡터의 내용을 교환한다. 재할당 시점이나 이동·복사 호출 횟수는 구현과 용량에 따라 달라질 수 있다. 예외 전달 및 처리 정보의 표현은 컴파일러와 ABI에 따라 다르다. [N4861 [container.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/container.requirements.general)

## 심화 교재

`static_assert(noexcept(log.swap(staged)))`는 이 타입의 해당 호출 식이 비투척 선언을 갖는지 확인한다. 기본 할당자를 사용하는 이 예제에서는 교환 조건도 충족한다. 함수 선언에 `noexcept`를 붙인다고 그 안의 복사나 할당이 안전해지는 것은 아니다. 예외가 그런 함수 밖으로 전파되려 하면 `std::terminate`가 호출된다. 실패 지점 이후에도 강한 보장을 유지하려면 결과를 확정하는 시점과 확정 후 가능한 실패를 함께 검토한다. [N4861 [vector.overview]](https://timsong-cpp.github.io/cppwp/n4861/vector.overview) · [N4861 [except.terminate]](https://timsong-cpp.github.io/cppwp/n4861/except.terminate)

## 실습 및 해설

실습마다 원본 사본에서 시작한다. 앞의 명령에서 소스 경로를 사본으로 바꾸어 빌드한다.

??? question "초급. 두 번째 삽입 직후 실패하기"
    `main`에서 첫 두 호출의 `FailAfter::first`를 `FailAfter::second`로 바꾼다. 두 실패 경로의 예외 문구와 로그를 적는다.

    ??? success "해설"
        두 경우에 `after second append`가 잡힌다. 직접 변경은 두 ID가 모두 들어간 `10 20 30`, 복사본을 쓰는 경로는 `10`이다. 직접 변경 뒤에는 예외가 발생해도 이미 수행한 삽입이 남는다.

??? question "중급. 같은 로그에서 다시 시도하기"
    `run_case`에서 마지막 `print_log` 호출 뒤에 다음 코드를 넣는다. 이미 반영된 값이 있는 경우 어떤 결과가 나올까?

    ```cpp
    if (failure != FailAfter::never) {
        update(log, FailAfter::never);
        print_log("  retry:", log);
    }
    ```

    ??? success "해설"
        직접 변경 후 재시도하면 `retry: 10 20 20 30`이다. 복사본을 사용한 경로는 재시도를 처음 상태에서 시작하므로 `retry: 10 20 30`이다. 실습의 재시도는 삽입이 성공하는 실행을 관찰한다.

??? question "고급. 교환 시점을 앞으로 옮기기"
    `append_pair_staged`의 `append_pair(staged, failure);`를 지운다. `log.swap(staged);` 바로 다음에 `append_pair(log, failure);`를 넣고 실패 경로를 실행한다. 이 구현의 계약을 설명한다.

    ??? success "해설"
        복사본은 여전히 스택 풀기 중 정리된다. 그러나 호출자의 로그에서 삽입을 진행했으므로 해당 실패 경로에 `after: 10 20`이 출력된다. 이 로그의 불변식은 유지되지만 강한 보장은 사라진다.

## 확인 퀴즈

??? question "Q1. 직접 변경에서 예외가 잡혔는데 왜 20이 남는가?"
    ??? success "정답과 해설"
        로그는 예외가 전파되는 함수보다 바깥에 살아 있다. 스택 풀기는 벗어난 범위의 객체를 소멸시키며, 완료된 삽입은 로그에 남는다.

??? question "Q2. 기본 보장의 조건 두 가지는 무엇인가?"
    ??? success "정답과 해설"
        자원 누수가 없어야 하고, 유지하기로 한 불변식이 깨지지 않아야 한다. 실패 후 내용은 달라질 수 있다.

??? question "Q3. swap이 비투척이면 append_pair_staged도 noexcept인가?"
    ??? success "정답과 해설"
        `Log staged = log`와 복사본의 삽입은 예외를 던질 수 있다. 앞선 작업에 성공한 다음에만 비투척 교환으로 결과를 확정한다.

??? question "Q4. 복사본의 두 번째 삽입에 실패하면 원본은 어떤 상태인가?"
    ??? success "정답과 해설"
        교환에 도달하지 않았으므로 원본은 호출 전의 10을 유지한다. 스택 풀기 중에 삽입을 완료한 복사본이 소멸한다.

[25. Ranges](ranges.md)에서는 원본과 별도로 보관할 값을 다시 구분한다. 이번에는 변경을 확정하는 대신, 순회에서 계산한 값을 나중에도 쓸 수 있도록 복사한다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [N4861 [except.ctor] — 스택 풀기와 소멸](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)
- [N4861 [except.handle] — 처리기 선택](https://timsong-cpp.github.io/cppwp/n4861/except.handle)
- [N4861 [except.terminate] — 종료 처리](https://timsong-cpp.github.io/cppwp/n4861/except.terminate)
- [Boost — 예외 안전성 보장](https://www.boost.org/doc/user-guide/exception-safety.html)
