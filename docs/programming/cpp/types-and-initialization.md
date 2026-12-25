# 01. 타입과 초기화

[입문 07. 파일 입출력, 예외, 스마트 포인터 맛보기](../cpp-basics/files-exceptions-and-smart-pointers.md)에서는 파일에서 읽은 값을 변수에 저장하고 자원을 객체로 관리했다. 이번에는 변수를 선언하는 한 줄에서 타입과 첫 값이 어떻게 정해지는지 확인한다. 복사한 값과 원본의 별명을 구분하는 것이 다음 강의에서 `const`의 적용 범위를 판단하는 출발점이다.

## 학습 목표

- 선언에서 초기화와 대입을 구분하고 중괄호가 어떤 변환을 거부하는지 예측한다.
- `auto`, `auto&`, `decltype(auto)`가 값과 참조 중 무엇을 만드는지 검사한다.
- 실행 결과와 어셈블리를 비교해 언어가 정하는 동작과 컴파일러의 코드 생성을 구분한다.

## 핵심 개념

### 변수를 만들 때 첫 값을 정하기

`int count{10};`은 이름이 `count`인 정수 객체를 만들면서 값 10을 준다. 같은 이름에 나중에 `count = 12;`라고 쓰면 기존 객체의 값을 바꾸는 대입이다. 선언에 `=`가 들어간 `int copy = count;`도 시작 값을 주는 초기화다.

| 선언 | 적용되는 초기화 | 이 선언으로 생기는 결과 |
| --- | --- | --- |
| `int x;` | 기본 초기화 | 함수 안의 일반 지역 `int`에는 초기값이 주어지지 않는다. |
| `int x = 10;` | 복사 초기화 | 값은 10이다. |
| `int x(10);` | 직접 초기화 | 값은 10이다. |
| `int x{10};` | 직접 리스트 초기화 | 값은 10이며 리스트의 축소 변환 규칙을 적용한다. |
| `int x{};` | 빈 리스트로 직접 리스트 초기화 | 이 `int`에는 값 초기화가 적용되어 0이 된다. |

이 표의 지역 `int x;`에 값을 쓰기 전에 `std::cout << x;`로 읽으면 C++20에서 정의되지 않은 동작이다. `static int x;`처럼 저장 기간이 달라지면 정적 초기화 규칙이 적용된다. 표의 각 행은 별도의 선언 예시다. [N4861 [dcl.init]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init) · [N4861 [basic.start.static]](https://timsong-cpp.github.io/cppwp/n4861/basic.start.static)

`int x = 3.5;`에서는 부동소수점 값의 소수 부분을 버려 3이 된다. `int x{3.5};`는 부동소수점에서 정수로 가는 축소 변환(narrowing) 때문에 컴파일이 거부된다. 소수 부분이 없는 `3.0`으로 바꾸어도 이 변환은 허용되지 않는다. `int x = {3.5};`도 리스트 초기화이므로 같은 규칙을 적용한다. [N4861 [conv.fpint]](https://timsong-cpp.github.io/cppwp/n4861/conv.fpint) · [N4861 [dcl.init.list]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.list)

### 복사할지 원본을 참조할지 정하기

`auto copy = limit;`에서는 초기화 식으로 새 객체의 타입을 추론한다. 예제의 `const int limit`에서 복사하면 `copy`는 `int`다. 값으로 추론하는 이 형태는 초기화 식에서 참조 관계와 객체 자체의 최상위 `const`를 이어받지 않는다. `auto& read_only = limit;`는 원본에 연결된 참조를 선언한다. 이때 타입은 `const int&`이므로 그 참조를 통해 값을 바꿀 수 없다. [N4861 [dcl.spec.auto]](https://timsong-cpp.github.io/cppwp/n4861/dcl.spec.auto)

## 실행 예제

첫 줄에서 세 초기값을 적어 보자. 다음 두 줄에서는 `copy`에 대입했을 때 `limit`도 바뀌는지, `alias`에 대입한 뒤 `snapshot`이 어떤 값을 보관하는지 예측한다. `static_assert`는 컴파일 중 조건을 검사한다. 여기서 `decltype(이름)`으로 선언된 타입을 얻고, `std::is_same_v<A, B>`로 두 타입이 같은지 확인한다.

```cpp
--8<-- "examples/cpp/01.cpp"
```

터미널에서 저장소 루트로 이동해 실행한다. `c++`는 입문 00에서 설치한 C++ 컴파일러다. `-std=c++20`은 사용할 언어 버전을, `-o`는 실행 파일 경로를 지정한다. `-Wall -Wextra`는 추가 경고를 켜고 `-Werror`는 경고를 오류로 처리한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/01.cpp -o "$lab_dir/cpp01"
"$lab_dir/cpp01"
```

예상 출력

```text
--8<-- "examples/cpp/expected/01.txt"
```

## 시스템 및 CPU 관점

타입은 어떤 연산과 변환이 적용되는지, 객체의 표현에 어떤 제약이 생기는지 정한다. 컴파일러는 의미가 보존되는 범위에서 지역 변수의 값을 레지스터에 두거나 상수로 대체할 수 있다. 아래 실험의 결과 42는 두 빌드에서 같다. 주소 출력이나 실행 시간처럼 환경에 의존하는 관찰은 별도로 해석한다.

## 심화 교재: 타입과 초기화

### 동작 모델

```mermaid
flowchart LR
    A["선언과 초기화 식"] --> B["타입 지정 또는 추론"]
    B --> C["초기화 형태에 따른 검사"]
    C --> D["값을 가진 객체 또는 원본에 묶인 참조"]
    C --> E["허용되지 않는 변환이면 컴파일 오류"]
```

`decltype(auto)` 선언은 초기화 식에 `decltype` 규칙을 적용한다. 예제에서 괄호 없는 이름 `count`에는 선언 타입 `int`가 적용된다. `(count)`는 이름으로 객체를 가리키는 일반 표현식으로 취급된다. 이 식은 이미 존재하는 객체를 가리키는 lvalue이므로 `decltype((count))`는 `int&`다. 마지막 출력의 두 복사본은 원본에 대입하기 전 값을 보관한다. [N4861 [dcl.type.decltype]](https://timsong-cpp.github.io/cppwp/n4861/dcl.type.decltype)

### 독립 컴파일러 실험

아래 코드를 각각 `init-conversion.cpp`와 `init-assembly.cpp`로 저장한다. 이 파일들은 저장소 예제를 포함하지 않는다.

#### 실험 1

`value`의 출력부터 예측한다. 첫 번째 실행 뒤 `value`의 선언을 `int value{input};`으로 바꾸고, 파일을 실행하지 않고 두 명령으로 진단 수준과 종료 상태를 비교한다.

```cpp
#include <iostream>

int main() {
    double input{3.5};
    int value = input;
    std::cout << value << '\n';
}
```

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic init-conversion.cpp -o "$lab_dir/conversion"
"$lab_dir/conversion"
# 선언을 중괄호 형태로 바꾼 뒤 각각 실행한다.
c++ -std=c++20 -Wall -Wextra -pedantic -fsyntax-only init-conversion.cpp
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only init-conversion.cpp
```

`-fsyntax-only`는 소스를 검사하고 실행 파일을 만들지 않는다. GCC 15.2에서 `int value{input};`은 첫 명령에서 `-Wnarrowing` 경고와 종료 상태 0, 두 번째 명령에서 오류와 0이 아닌 종료 상태를 냈다. 변수 대신 리터럴을 쓴 `int value{3.0};`은 같은 컴파일러에서 두 명령 모두 오류다. C++20의 리스트 초기화 규칙에서는 두 선언 모두 축소 변환을 포함해 올바르지 않다. `-Werror`는 이 실습에서 경고 단계의 진단도 실패로 처리하기 위해 사용한다. [N4861 [dcl.init.list]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.list)

#### 실험 2

`answer`에서 42가 메모리를 거쳐 반환될지, 바로 반환 레지스터에 들어갈지 예측한다.

```cpp
#include <iostream>

int answer() {
    int result{42};
    return result;
}

int main() {
    std::cout << answer() << '\n';
}
```

```bash
lab_dir=$(mktemp -d)
for level in 0 2; do
    c++ -std=c++20 -Wall -Wextra -Werror -O"$level" init-assembly.cpp -o "$lab_dir/init-O$level"
    "$lab_dir/init-O$level"
    c++ -std=c++20 -O"$level" -S init-assembly.cpp -o "$lab_dir/init-O$level.s"
done
diff -u "$lab_dir/init-O0.s" "$lab_dir/init-O2.s"
```

### CPU 실행 및 성능 분석

`-S`는 어셈블리 파일에서 컴파일을 멈춘다. 위 두 실행은 모두 `42`를 출력한다. `diff`에서 `answer`의 본체와 `main`의 호출 유무를 살펴본다. 최적화로 함수 호출이나 지역 객체용 스택 슬롯이 생략될 수 있다. 예를 들어 AArch64에서는 `mov w0, #42` 다음에 `ret`으로 반환할 수 있다. 실제 명령은 사용한 컴파일러와 대상에 따라 확인한다.

## 실습 및 해설

### 난이도별 실습 및 해설

실험 1과 2의 소스는 각각 독립적으로 컴파일할 수 있다. 새로운 변형을 시작할 때는 해당 실험의 원래 코드를 사용한다.

??? question "초급. 빈 중괄호의 값과 대입 순서"
    실험 1에서 `input`의 선언을 지우고 `value`의 선언을 `int value{};`로 바꾼다. 첫 출력 뒤에 `value = 10;`과 같은 출력문을 한 번 더 넣는다. 두 줄을 예측한 뒤 실험 1의 실행 명령으로 확인한다.

    ??? success "해설"
        첫 줄은 `0`, 둘째 줄은 `10`이다. 빈 리스트로 객체를 만들 때 0으로 초기화하고, 그 객체에 10을 대입한다.

??? question "중급. 축소 변환과 최적화 수준"
    실험 1에서 `input`의 선언을 지우고 `int value{3.0};`을 `-O0`과 `-O2` 각각에서 `-fsyntax-only` 명령으로 확인한다. 실험 2는 두 수준으로 빌드해 실행 결과와 어셈블리의 반환 부분을 각각 비교한다.

    ??? success "해설"
        두 수준 모두 중괄호 안의 실수에서 정수로 가는 변환을 거부한다. 정의된 실험 2에서는 두 실행이 모두 42를 출력한다. 스택 접근이나 호출의 차이는 해당 빌드의 어셈블리에서 판단한다.

??? question "고급. 괄호 하나로 복사와 참조 비교하기"
    아래 파일을 `init-deduction.cpp`로 저장하고 실험 1의 실행 명령에서 소스 경로를 바꾼다. `alias`의 괄호를 제거하면 어떤 줄이 달라지는지 예측하고 다시 빌드한다.

    ```cpp
    #include <iostream>

    int main() {
        int source{7};
        int& ref = source;
        auto copy = ref;
        decltype(auto) alias = (source);
        copy = 8;
        alias = 9;
        std::cout << source << ' ' << copy << ' ' << alias << '\n';
    }
    ```

    ??? success "해설"
        처음에는 `9 8 9`가 나온다. `alias`를 `= source`로 초기화하면 새 `int`가 만들어져 `7 8 9`가 나온다. `ref`에서 `auto`로 얻은 `copy`는 두 버전에서 독립된 값이다.

## 확인 퀴즈

??? question "Q1. int n = 10;의 등호는 어떤 동작을 뜻하는가?"
    ??? success "정답과 해설"
        이 줄은 `n`을 선언하고 초기값을 준다. 이미 선언된 `n`에 `n = 10;`을 실행하면 대입이다.

??? question "Q2. int n{3.0};을 컴파일할 수 있는가?"
    ??? success "정답과 해설"
        부동소수점에서 정수로 가는 축소 변환을 리스트 초기화에서 허용하지 않으므로 컴파일이 거부된다.

??? question "Q3. const int n{5};에서 auto a = n;과 auto& b = n;의 타입은?"
    ??? success "정답과 해설"
        `a`는 새 `int`다. `b`는 `const int&`이며 원본을 읽을 수 있다.

??? question "Q4. int n{5};에서 decltype(auto) r = (n); 뒤 r = 6;의 결과는?"
    ??? success "정답과 해설"
        괄호로 감싼 `(n)`은 기존 객체를 가리키는 lvalue다. `r`은 `int&`이므로 `n`의 값이 6이 된다.

[02. const와 constexpr](const-and-constexpr.md)에서 수정할 수 없는 값과 컴파일 중에 값이 요구되는 문맥을 구분한다.

## 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [N4861 [dcl.init] — 초기화 형태와 스칼라 초기화](https://timsong-cpp.github.io/cppwp/n4861/dcl.init)
- [N4861 [dcl.init.list] — 리스트 초기화와 축소 변환](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.list)
- [N4861 [dcl.spec.auto] — 자리표시자 타입 추론](https://timsong-cpp.github.io/cppwp/n4861/dcl.spec.auto)

### 참고 자료

- [AAPCS64 — AArch64 인자와 반환 값 전달 규약](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션 — 최적화 수준별 동작](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
