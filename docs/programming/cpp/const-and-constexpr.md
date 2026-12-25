# 02. const와 constexpr

[01. 타입과 초기화](types-and-initialization.md)에서는 값을 복사한 변수와 원본을 참조하는 이름을 구분했다. 이번에는 그 참조로 값을 수정할 수 있는지, 선언에 쓰인 값에 컴파일러의 상수 평가가 필요한지를 차례로 확인한다.

## 학습 목표

- `const` 객체와 `const` 참조를 선언하고 원본을 수정했을 때 읽히는 값을 예측한다.
- 같은 `constexpr` 함수를 일반 호출과 상수 표현식이 필요한 문맥에서 사용한다.
- `consteval`이 요구하는 호출 조건과 `constinit`이 요구하는 초기화 조건을 구분한다.

## 핵심 개념

### const로 수정을 제한하기

`const unsigned measured = square(side);`는 계산 결과를 새 객체에 저장한다. `square(side)`의 입력은 프로그램 실행 중 결정되어도 된다. 입문에서 본 `const T&`는 객체에 복사 없이 접근하는 참조다. `const unsigned& read_only = side;`로 선언하면 `read_only`를 통한 대입은 거부되지만, 원본 `side`가 수정 가능한 변수이므로 `++side` 이후 `read_only`로 읽는 값도 달라진다. [N4861 [dcl.type.cv]](https://timsong-cpp.github.io/cppwp/n4861/dcl.type.cv)

### constexpr로 상수 표현식 만들기

**상수 표현식**은 언어가 정한 상수 평가 조건을 만족하는 식이다. 예를 들어 `std::array<int, 4>`에서 두 번째 템플릿 인자는 배열의 원소 개수다. 이 위치에 변수 이름을 쓰려면 그 변수의 값이 상수 표현식의 조건을 만족해야 한다. `constexpr unsigned fixed = square(4u);`처럼 이 예제의 정수 변수를 선언하면 상수 표현식으로 초기화해야 하고 그 값은 수정할 수 없다. [N4861 [expr.const]](https://timsong-cpp.github.io/cppwp/n4861/expr.const) · [N4861 [temp.arg.nontype]](https://timsong-cpp.github.io/cppwp/n4861/temp.arg.nontype)

함수 선언의 `constexpr`는 조건을 만족하는 호출을 상수 평가에 쓸 수 있게 한다. `square(4u)`는 `fixed`의 초기화에 쓸 수 있고, 실행 중 얻은 `side`도 일반 호출에 전달할 수 있다. 예제의 `4u`는 부호 없는 정수 리터럴이다. `square`는 작은 입력으로 제곱을 관찰하는 함수이며, 더 큰 값에서는 `unsigned` 연산 결과가 타입의 범위를 기준으로 순환할 수 있다. [N4861 [dcl.constexpr]](https://timsong-cpp.github.io/cppwp/n4861/dcl.constexpr) · [N4861 [basic.fundamental]](https://timsong-cpp.github.io/cppwp/n4861/basic.fundamental)

## 실행 예제

`argc`는 프로그램 이름을 포함한 명령줄 인수 개수다. 아래 두 호출에서 `side`는 각각 4와 5에서 시작한다. `++side` 뒤에 첫 출력의 어느 값이 바뀌는지, 배열 크기와 카운터도 바뀌는지 예측한다. `slots{}`의 `{}`는 이 배열의 네 정수 원소를 모두 0으로 초기화한다.

```cpp
--8<-- "examples/cpp/02.cpp"
```

저장소 루트에서 컴파일한다. 두 번째 실행의 `extra`는 인수 개수를 하나 늘리는 임의의 문자열이다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/02.cpp -o "$lab_dir/cpp02"
"$lab_dir/cpp02"
"$lab_dir/cpp02" extra
```

인수 없이 실행할 때의 예상 출력

```text
--8<-- "examples/cpp/expected/02.txt"
```

`extra`를 전달하면 첫 줄은 `const snapshot and view: 25 6`이다. `measured`는 증가 전의 5를 제곱한 25를 저장하고, `read_only`는 증가 후의 6을 읽는다. 두 실행에서 배열 크기는 4이고 각 프로세스의 `visits`는 0에서 시작한다.

## 시스템 및 CPU 관점

상수 표현식이 필요한 선언은 최적화 수준과 관계없이 컴파일러가 검사한다. 일반 호출도 입력이 고정되어 있으면 컴파일러가 결과를 미리 계산하는 상수 접힘을 적용할 수 있다. 명령줄에 따라 달라지는 값을 계산할 때는 곱셈 명령이나 동등한 다른 명령이 남을 수 있다.

## 심화 교재: const와 constexpr

### 동작 모델

```mermaid
flowchart LR
    A["함수 호출"] --> B{"이 위치에 상수 평가가 필요한가?"}
    B -->|필요함| C["상수 표현식 조건 검사"]
    C --> D["조건을 만족하면 상수로 사용"]
    C --> E["조건을 어기면 컴파일 오류"]
    B -->|일반 호출| F["실행 의미에 따라 계산하고 필요하면 최적화"]
```

이 예제의 `consteval` 함수 `checked_size`는 일반 코드에서 호출하는 지점에 상수 표현식을 요구한다. `checked_size(2u)`는 4가 되지만 `main`에서 `checked_size(side)`를 호출하면 컴파일이 거부된다. 함수 본체에서 매개변수 `side`를 `square`로 넘기는 것은 허용된다. 바깥의 즉시 호출 전체가 상수 평가 조건을 만족하는지 본다. [N4861 [dcl.constexpr]](https://timsong-cpp.github.io/cppwp/n4861/dcl.constexpr) · [N4861 [expr.const]](https://timsong-cpp.github.io/cppwp/n4861/expr.const)

`constinit unsigned visits = 0;`은 정적 저장 기간을 가진 변수의 초기화가 정적 초기화 단계에서 이루어져야 한다는 요구다. `thread_local` 변수에도 쓸 수 있다. 예제에서 `++visits`가 가능한 이유는 변수의 타입이 수정 가능한 `unsigned`이기 때문이다. `constinit`만으로는 `static_assert(visits == 0u)`에서 `visits`를 읽을 수 없다. [N4861 [dcl.constinit]](https://timsong-cpp.github.io/cppwp/n4861/dcl.constinit) · [N4861 [basic.start.static]](https://timsong-cpp.github.io/cppwp/n4861/basic.start.static)

### 독립 컴파일러 실험

#### 실험 1

아래를 `constant-assembly.cpp`로 저장한다. `fixed`와 `runtime`은 같은 함수를 호출한다. 두 함수에 각각 어떤 명령이 남을지 예상한 뒤 비교한다.

```cpp
#include <iostream>

constexpr unsigned square(unsigned x) {
    return x * x;
}

unsigned fixed() {
    return square(4u);
}

unsigned runtime(unsigned x) {
    return square(x);
}

int main(int argc, char*[]) {
    std::cout << fixed() << ' ' << runtime(argc > 1 ? 5u : 4u) << '\n';
}
```

```bash
lab_dir=$(mktemp -d)
for level in 0 2; do
    c++ -std=c++20 -Wall -Wextra -Werror -O"$level" constant-assembly.cpp -o "$lab_dir/constant-O$level"
    "$lab_dir/constant-O$level" extra
    c++ -std=c++20 -O"$level" -S constant-assembly.cpp -o "$lab_dir/constant-O$level.s"
done
diff -u "$lab_dir/constant-O0.s" "$lab_dir/constant-O2.s"
```

#### 실험 2

아래를 `constant-check.cpp`로 저장한다. 먼저 컴파일과 실행을 확인한다. 그다음 두 번째 `ordinary` 호출만 `immediate`로 바꾸고, 컴파일러가 어느 식을 거부하는지 확인한다.

```cpp
#include <iostream>

constexpr unsigned ordinary(unsigned n) { return n + 1u; }
consteval unsigned immediate(unsigned n) { return ordinary(n); }

int main(int argc, char*[]) {
    unsigned live = argc > 1 ? 5u : 4u;
    std::cout << immediate(4u) << ' ' << ordinary(4u) << ' ' << ordinary(live) << '\n';
}
```

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic constant-check.cpp -o "$lab_dir/check"
"$lab_dir/check" extra
# ordinary(live)를 immediate(live)로 바꾼 뒤 실행한다. 이 명령은 실패해야 한다.
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only constant-check.cpp
```

### CPU 실행 및 성능 분석

실험 1은 두 수준에서 모두 `16 25`를 출력한다. `fixed`의 `return square(4u);`는 상수 표현식을 요구하지 않는 문맥이다. AArch64로 최적화할 때 `fixed`의 예시 명령은 `mov w0, #16`과 `ret`이고, 실행 중 값을 받는 `runtime`에는 `mul w0, w0, w0`과 `ret`이 가능하다. 자신의 어셈블리에서는 각 함수의 본체를 찾아 즉시값, 곱셈 또는 호출이 남는지 확인한다.

## 실습 및 해설

### 난이도별 실습 및 해설

실험 파일을 활용할 때는 각 실습을 시작하기 전에 원래 코드로 되돌린다.

??? question "초급. const로 읽는 별명과 값 복사"
    아래를 `constant-view.cpp`로 저장하고 실험 2의 실행 명령에서 소스 경로를 바꾼다. 첫 결과를 예측한 뒤 `ref = 7;`을 출력 바로 앞에 추가하고 `-fsyntax-only`로 확인한다.

    ```cpp
    #include <iostream>

    int main() {
        int value{4};
        const int snapshot = value;
        const int& ref = value;
        value = 6;
        std::cout << snapshot << ' ' << ref << '\n';
    }
    ```

    ??? success "해설"
        출력은 `4 6`이다. `snapshot`은 초기화 당시의 값을 저장하고 `ref`는 원본을 읽는다. `ref = 7;`은 `const` 참조를 통해 객체를 수정하려 하므로 거부된다.

??? question "중급. 호출에 필요한 조건 비교하기"
    실험 2의 원래 버전을 `extra`와 함께 실행한다. 이어 `ordinary(live)`를 `immediate(live)`로 바꾸고 `-O0`과 `-O2`에서 각각 컴파일한다. 마지막으로 `immediate(4u)`를 `ordinary(4u)`로 바꾼 뒤 그 앞에 `constexpr unsigned verified = ordinary(4u);`와 `static_assert(verified == 5u);`를 넣고, 세 번째 호출은 원래대로 되돌린다.

    ??? success "해설"
        실행 가능한 두 버전은 모두 `5 5 6`을 출력한다. `immediate(live)`의 인자는 실행 중 변수이므로 두 최적화 수준에서 거부된다. `ordinary(4u)`는 `verified`의 상수 초기화에 쓰이고, `ordinary(live)`는 실행 중 호출할 수 있다.

??? question "고급. 수정 가능한 정적 초기화 변수 검사하기"
    아래를 `constant-counter.cpp`로 저장하고 실험 2의 실행 명령에서 소스 경로를 바꾼다. 첫 실행 뒤 `counter`의 초기화 식을 `initial_value()`로 바꾸어 다시 컴파일한다. 원래 코드의 `counter`에 대해 `static_assert(counter == 2);`도 별도 변형에서 검사한다.

    ```cpp
    #include <iostream>

    int initial_value() { return 2; }

    constinit int counter = 2;

    int main() {
        ++counter;
        std::cout << counter << '\n';
    }
    ```

    ??? success "해설"
        원래 코드는 `3`을 출력한다. 일반 함수 호출 `initial_value()`는 이 초기화에서 동적 초기화를 요구하므로 `constinit` 선언이 거부된다. 이 변형에서 `initial_value`에 `constexpr`를 붙이면 컴파일되고 다시 3을 출력한다. `counter`는 수정 가능한 변수이므로 `static_assert`의 비교에서 값을 읽는 변형은 거부된다.

## 확인 퀴즈

??? question "Q1. 실행 중 입력으로 const 변수에 첫 값을 줄 수 있는가?"
    ??? success "정답과 해설"
        가능하다. 예제의 `measured`는 명령줄에 따라 다른 결과로 초기화되며 이후에 그 객체에 대입할 수 없다. 반대로 `const int n = 4;`처럼 상수로 초기화된 정수는 상수 표현식에서 사용 가능한 경우가 있다.

??? question "Q2. constexpr 함수에 실행 중에 정해진 값을 넘길 수 있는가?"
    ??? success "정답과 해설"
        일반 호출에서는 가능하다. 상수 표현식이 필요한 `fixed`의 초기화처럼 호출 위치에 요구가 추가되면 인자와 함수 실행이 그 조건을 만족해야 한다.

??? question "Q3. main의 checked_size(side)를 -O2로 컴파일하면 허용되는가?"
    ??? success "정답과 해설"
        `side`의 값을 읽는 즉시 호출은 상수 표현식이 될 수 없으므로 최적화 수준에 관계없이 거부된다.

??? question "Q4. constinit 변수에 ++를 적용할 수 있는가?"
    ??? success "정답과 해설"
        예제의 `visits`처럼 수정 가능한 정수 타입이라면 가능하다. `constinit`은 초기화 시점에 제약을 건다.

`square(side)` 호출에서 `side`를 넘긴 것처럼 [03. 함수](functions.md)에서도 인자를 전달한다. 값을 건넬 때와 참조로 원본에 접근할 때의 차이를 살펴본다.

## 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [N4861 [dcl.type.cv] — const 한정과 접근 경로](https://timsong-cpp.github.io/cppwp/n4861/dcl.type.cv)
- [N4861 [dcl.constexpr] — constexpr와 consteval](https://timsong-cpp.github.io/cppwp/n4861/dcl.constexpr)
- [N4861 [expr.const] — 상수 표현식과 즉시 호출](https://timsong-cpp.github.io/cppwp/n4861/expr.const)
- [N4861 [dcl.constinit] — 정적 초기화 요구](https://timsong-cpp.github.io/cppwp/n4861/dcl.constinit)

### 참고 자료

- [AAPCS64 — AArch64 인자와 반환 값 전달 규약](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션 — 최적화 수준별 동작](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
