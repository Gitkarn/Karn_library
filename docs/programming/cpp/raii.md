# 12. RAII

임시 파일을 연 함수가 중간에 `return`하거나 예외를 던지면 누가 파일을 닫을까? 파일 열기부터 실패한 경우에도 같은 정리 코드가 필요할까? [11. 소멸자](destructors.md)에서 본 파괴 순서를 이용해, 실행 경로마다 파일을 여는 횟수와 닫는 횟수를 예측해 보자.

## 학습 목표

- 자원을 사용하는 코드에서 누가 정리를 책임지는지 찾고, 소유 객체의 수명으로 정리 시점을 설명한다.
- 정상 반환, 조기 반환, 예외, 획득 실패에서 정리 횟수와 출력 순서를 예측한다.
- 표준 RAII 도구를 선택하고, 자원 빌리기와 소유권 넘기기를 구분한다.

## 핵심 개념

### 소유권과 수명

**RAII**(Resource Acquisition Is Initialization)는 파일, 메모리, 잠금 같은 자원의 정리 책임을 객체의 수명에 묶는 관용구다. 초기화하면서 자원을 확보하거나 인수하고, 소유 객체가 파괴될 때 대응하는 정리 동작을 실행한다. 예제에서 열린 파일을 **소유**한다는 말은 파일을 닫을 책임이 있다는 뜻이다. 쓰기 함수에는 파일을 잠시 **빌려** 주고, 닫는 책임은 소유자에게 둔다.

- **반환.** 함수가 끝나거나 중간에 `return`하면 그 범위에서 생성이 끝난 지역 객체가 생성 완료의 역순으로 파괴된다. 정리를 소멸자에 맡기면 반환 지점마다 닫는 코드를 추가할 필요가 없다. [N4861 [stmt.jump]](https://timsong-cpp.github.io/cppwp/n4861/stmt.jump)
- **예외.** 함수 밖의 `catch`로 제어가 이동하는 동안 생성이 끝난 지역 객체가 역순으로 파괴된다. 이를 **스택 풀기**(stack unwinding)라고 한다. 파일을 소유한 멤버의 소멸도 이때 일어나므로 `catch`가 실행되기 전에 파일을 닫는다. [N4861 [except.ctor]](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)
- **생성 실패.** 예제처럼 다른 생성자에게 위임하지 않는 생성자에서 예외가 나면, 완성되지 않은 전체 객체의 소멸자는 호출되지 않는다. 이미 초기화된 멤버는 정리된다. 파일 열기에 실패하면 소유 멤버가 비어 있으므로 닫을 파일이 없다. 파일을 소유한 뒤 생성자의 다음 작업에서 실패했다면 그 멤버가 파일을 닫는다. 따라서 자원을 얻자마자 소유 멤버에 넣고, 실패할 수 있는 후속 작업은 그 뒤에 한다. [N4861 [except.ctor]](https://timsong-cpp.github.io/cppwp/n4861/except.ctor) · [N4861 [unique.ptr.single.dtor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.dtor)

### C 파일 API 먼저 읽기

C++ 입문에서 파일 스트림으로 시작했다면 여기서는 `<cstdio>`가 제공하는 C 표준 입출력 인터페이스를 읽으면 된다. `std::FILE*`는 열린 스트림을 관리하는 객체를 가리키는 포인터다. 파일 이름이나 파일의 내용 자체를 뜻하지 않는다.

| 코드 | 역할 |
|---|---|
| `std::tmpfile()` | 읽기와 쓰기가 가능한 임시 이진 파일을 열고 스트림 포인터를 돌려준다. 열지 못하면 `nullptr`를 반환한다. |
| `std::fputs(..., file)` | 열린 스트림에 문자열을 쓴다. |
| `std::fclose(file)` | 스트림을 닫으면서 버퍼에 남은 출력을 내보낸다. 성공은 `0`, 오류는 `EOF`로 알린다. `std::tmpfile()`로 만든 파일은 닫힐 때 자동 삭제된다. |

[N4861 [c.files] — C++의 C 파일 API](https://timsong-cpp.github.io/cppwp/n4861/c.files) · [WG14 N1570 §7.21.4.3 — 임시 파일](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf#page=321)

### 배타적 소유와 표준 도구

이 예제는 파일 하나에 소유자 하나를 둔다. 파일 주소를 담은 원시 포인터 멤버만 있는 소유 클래스를 기본 복사하면 포인터 값도 복사된다. 두 객체가 모두 같은 파일을 닫으려 하면 이중 해제가 된다. 직접 소유 타입을 작성할 때는 복사 생성자와 복사 대입을 모두 `= delete`로 막을 수 있다. 예제의 `Session`은 복사할 수 없는 `std::unique_ptr`을 멤버로 두어 복사 생성과 복사 대입이 모두 금지된다. `std::unique_ptr` 자체의 이동은 자원을 복제하지 않고 정리 책임을 새 소유자에게 넘긴다. [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign) · [N4861 [unique.ptr]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr)

| 자원 | C++20 도구 | 파괴 시 하는 일 |
|---|---|---|
| 가변 길이의 값 목록 | `std::vector<T>` | 원소를 파괴하고 자신이 관리하는 저장 공간을 반환한다. |
| 동적으로 만든 객체 하나 | `std::make_unique<T>(...)`로 만든 `std::unique_ptr<T>` | 기본 설정에서 소유 객체를 `delete`한다. |
| C++ 파일 스트림 | `std::ifstream`, `std::ofstream` | 내부 파일 버퍼가 열린 파일을 닫는다. |
| 뮤텍스 잠금 | `std::lock_guard` | 범위를 벗어날 때 잠금을 푼다. 뮤텍스 자체는 가드보다 오래 살아 있어야 한다. |
| C API가 반환한 `FILE*` | `std::unique_ptr<std::FILE, FileCloser>` | 사용자 지정 정리 함수 객체(deleter)로 `std::fclose`를 호출한다. |

자원에 맞는 표준 타입을 멤버로 쓰면 `Session`처럼 소멸자나 복사 연산을 직접 작성하지 않고도 멤버의 정리·복사 규칙을 따를 수 있다. 이를 **Rule of Zero**라고 한다. 표준 C++ 파일 입출력만 필요하다면 파일 스트림을 사용한다. 이 예제에서는 C API가 넘긴 포인터의 소유권을 다루기 위해 `FILE*`을 사용한다. [N4861 [container.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/container.requirements.general) · [N4861 [filebuf.cons]](https://timsong-cpp.github.io/cppwp/n4861/filebuf.cons) · [N4861 [thread.lock.guard]](https://timsong-cpp.github.io/cppwp/n4861/thread.lock.guard)

| `unique_ptr` 연산 | 포인터와 정리 책임에 일어나는 일 |
|---|---|
| `get()` | 포인터를 빌려 준다. 기존 소유자가 계속 정리를 책임진다. 빌린 포인터는 자원이 열린 동안만 사용한다. |
| `release()` | 포인터를 반환하고 소유자를 비운다. 이 호출은 자원을 닫지 않으므로, 받은 쪽에서 정리를 맡아야 한다. 두 `unique_ptr` 사이에서는 이동으로 소유권을 넘길 수 있다. |
| `reset()` | 저장된 포인터를 비운 뒤 기존 자원을 정리한다. `reset(new_pointer)`는 새 포인터를 먼저 저장하고, 기존 포인터가 비어 있지 않았다면 그 자원을 정리한다. |

`file_.get()`을 `std::fputs`에 전달하면 쓰기만 하며, 이 주소를 또 다른 소유자에게 등록하거나 직접 닫으면 배타적 소유가 깨진다. [N4861 [unique.ptr.single.observers]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.observers) · [N4861 [unique.ptr.single.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.modifiers)

## 실행 예제

정상 경로에서는 임시 파일에 한 줄을 쓴다. 마지막 경로는 획득 실패를 재현하기 위해 `std::tmpfile()` 대신 `nullptr`로 소유 멤버를 초기화한다. 나머지 경로는 임시 파일을 만들 수 있는 환경에서 실행한다.

`file_`은 멤버 초기화 리스트에서 파일을 즉시 인수한다. `FileCloser`는 `unique_ptr`이 비어 있지 않을 때만 호출된다. 실행하기 전에 어느 구간에서 `close file`이 출력될지, 예외 경로에서는 `caught`와 어느 쪽이 먼저일지 적어 보자.

```cpp
--8<-- "examples/cpp/12.cpp"
```

저장소 루트에서 C++20으로 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror examples/cpp/12.cpp -o /tmp/karn-cpp12
/tmp/karn-cpp12
```

예상 출력

```text
--8<-- "examples/cpp/expected/12.txt"
```

| 경로 | 획득 / 닫기 호출 | 순서의 이유 |
|---|---:|---|
| 정상 | 1 / 1 | `write done` 뒤 함수가 끝나며 `session`이 파괴된다. |
| 조기 반환 | 1 / 1 | `return early` 뒤 블록을 벗어나며 같은 소멸이 일어난다. |
| 작업 중 예외 | 1 / 1 | `throw` 뒤 스택을 풀며 `close file`을 출력한 다음 바깥 `catch`가 실행된다. |
| 획득 실패 | 0 / 0 | `file_`은 비어 있고 `Session`은 완성되지 않는다. 머리말 뒤에 `caught: open failed`가 나온다. |

## 흔한 오해

- **“파일을 닫으면 쓰기 작업도 취소된다.”** 임시 파일의 자동 삭제는 그 파일에 적용된다. 이미 다른 파일이나 외부 시스템에 반영한 변경을 되돌리려면 별도의 롤백이나 트랜잭션이 필요하다. 예제는 닫기에 성공하면 `close file`을 출력하고, 실패하면 표준 오류에 `close failed`를 남긴다. 호출자가 닫기 오류를 처리해야 한다면 결과를 돌려주는 명시적 닫기 메서드를 설계하고, 소멸 경로에서 사용하는 정리 함수는 예외를 던지지 않게 한다. [N4861 [c.files]](https://timsong-cpp.github.io/cppwp/n4861/c.files) · [N4861 [unique.ptr.single.dtor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.dtor)
- **“예외면 언제나 정리된다.”** 예제에는 예외를 받는 바깥 처리기가 있다. 일치하는 처리기가 없어 `std::terminate`가 호출되면 그 전에 스택을 풀지는 구현 정의다. `std::abort()`처럼 프로그램을 즉시 종료하는 경우에도 지역 객체 소멸에 의존할 수 없다. [N4861 [except.terminate]](https://timsong-cpp.github.io/cppwp/n4861/except.terminate) · [N4861 [stmt.jump]](https://timsong-cpp.github.io/cppwp/n4861/stmt.jump)

## 심화 교재

### 시스템 및 CPU 관점

C++가 정하는 것은 이 예제의 객체 파괴 순서와 `unique_ptr`이 정리 함수를 호출하는 조건이다. `std::fclose`는 C 라이브러리가 제공하며, 실제 버퍼 처리와 운영체제 호출은 실행 환경에 따라 달라진다. 컴파일러가 소멸자 코드를 호출 위치에 펼치더라도 같은 실행 조건에서는 로그 순서를 보존해야 한다. [N4861 [intro.abstract]](https://timsong-cpp.github.io/cppwp/n4861/intro.abstract) · [N4861 [c.files]](https://timsong-cpp.github.io/cppwp/n4861/c.files)

### 독립 컴파일러 실험

예제를 최적화 없이 빌드한 뒤 최적화를 켜서 다시 빌드한다. 두 출력이 같다면 `diff`는 아무것도 출력하지 않는다. 특히 예외 경로의 `close file`이 두 빌드 모두에서 `caught: work failed`에 앞서는지 확인한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -O0 examples/cpp/12.cpp -o /tmp/karn-cpp12-O0
c++ -std=c++20 -Wall -Wextra -Werror -O2 examples/cpp/12.cpp -o /tmp/karn-cpp12-O2
/tmp/karn-cpp12-O0 > /tmp/karn-cpp12-O0.txt
/tmp/karn-cpp12-O2 > /tmp/karn-cpp12-O2.txt
diff -u /tmp/karn-cpp12-O0.txt /tmp/karn-cpp12-O2.txt
```

## 실습 및 해설

예제의 사본을 만들고 각 실습을 원본 상태에서 시작한다.

??? question "초급. 쓰고 나서 조기 반환하기"
    `run`의 조기 반환 분기에서 `return early` 출력 바로 앞에 `session.write();`를 넣는다. 이 구간의 출력 순서와 닫기 횟수를 예측한 뒤 실행한다.

    ??? success "해설"
        `open file`, `write done`, `return early`, `close file` 순이다. 쓰기는 파일을 빌려 사용하므로 소유권은 `file_`에 남고, 반환 시 한 번 닫힌다.

??? question "중급. 생성 도중 파일을 연 뒤 실패시키기"
    획득 실패 경로에서도 멤버 초기화가 `file_{std::tmpfile()}`이 되게 고친다. 생성자 본문의 `std::puts("open file");` 다음 줄에 `if (fail_acquire) { throw std::runtime_error{"setup failed"}; }`를 넣는다. 마지막 경로의 머리말도 `[setup failure]`로 바꾸고 결과를 예측한다.

    ??? success "해설"
        마지막 경로에서 `open file`, `close file`, `caught: setup failed` 순으로 출력한다. `Session`의 생성은 완료되지 않았어도, 이미 만들어진 `file_`이 파일을 소유하므로 정리가 실행된다.

??? question "고급. 파일 소유자를 복사해 보기"
    `run`에서 `Session session{...};` 다음 줄에 `Session duplicate = session;`을 넣어 컴파일만 한다. 컴파일러가 어느 멤버 때문에 복사를 거부하는지 오류 메시지에서 찾는다.

    ??? success "해설"
        `Session`을 복사하려면 멤버인 `std::unique_ptr<std::FILE, FileCloser>`도 복사해야 한다. 이 타입의 복사 생성자는 삭제되어 있으므로 컴파일러가 두 번째 소유자를 만드는 코드를 거부한다.

## 확인 퀴즈

??? question "Q1. 조기 반환과 바깥 catch가 받는 예외에서 같은 정리가 실행되는 이유는?"
    어느 객체가 언제 파괴되는지 한 문장으로 설명해 보자.

    ??? success "정답과 해설"
        두 경로 모두 생성이 끝난 지역 객체 `session`이 파괴되고, 그 멤버 `file_`이 정리 함수 객체를 호출한다. 예외 경로에서는 바깥 `catch`에 들어가기 전에 실행된다.

??? question "Q2. 파일 열기에 실패하면 close file이 나오는가?"
    완성된 멤버가 있는지와 멤버가 파일을 갖고 있는지는 각각 따져 본다.

    ??? success "정답과 해설"
        출력되지 않는다. `file_`은 초기화되었지만 빈 `unique_ptr`이므로 파괴 시 정리 함수를 호출하지 않는다.

??? question "Q3. get(), release(), reset() 중 기존 파일을 지금 닫고 소유자를 비우는 연산은?"
    나머지 두 연산이 정리 책임을 어떻게 다루는지도 설명해 보자.

    ??? success "정답과 해설"
        인수 없는 `reset()`이다. `get()`은 기존 소유권을 유지하면서 주소만 빌려 주고, `release()`는 닫지 않고 소유권을 내려놓는다.

??? question "Q4. 원시 포인터 값만 복사하면 파일도 독립적으로 복제되는가?"
    두 복사본의 정리 경로에서 어떤 일이 생기는지 생각해 보자.

    ??? success "정답과 해설"
        두 포인터가 같은 파일을 가리킨다. 두 복사본이 정리를 맡으면 같은 파일을 두 번 닫으려 하므로, 이 예제는 복사를 막는 소유 멤버를 사용한다.

??? question "Q5. RAII로 파일을 닫으면 이미 전송한 데이터도 되돌아가는가?"
    파일 닫기와 쓰기 작업의 효과를 구분해 보자.

    ??? success "정답과 해설"
        파일을 닫으면 보유한 자원이 정리된다. 이미 외부에 반영된 변경을 되돌리려면 별도의 롤백 동작이 필요하다.

[13. 복사](copying.md)에서는 각 객체가 독립된 값을 가져야 할 때 복사가 어떤 의미인지 살펴본다. 이 강의의 파일처럼 소유자가 하나여야 하는 경우에는 복사를 막고, 필요하면 [14. 이동](moving.md)으로 정리 책임을 넘긴다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 문서 목록](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/#mailing2020-04)
- [N4861 [stmt.jump] — 블록을 벗어날 때의 파괴](https://timsong-cpp.github.io/cppwp/n4861/stmt.jump)
- [N4861 [except.ctor] — 스택 풀기와 생성 실패](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)
- [N4861 [unique.ptr] — 배타적 소유와 정리 함수 객체](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr)
