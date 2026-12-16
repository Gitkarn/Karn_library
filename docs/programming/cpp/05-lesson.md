# 05. 참조

## 학습 목표

참조의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

참조는 초기화 시 대상에 결합하며 재결합하지 않는다. const 참조는 조건에 따라 임시 객체 수명을 연장한다.

## 실행 예제

```cpp
#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <memory>
#include <utility>
#include <concepts>
#include <algorithm>
#include <iterator>
#include <stdexcept>
#include <ranges>
#include <thread>
#include <atomic>
#include <numeric>
#include <chrono>

int main() {
    int x=1,y=2; int& r=x; r=y; std::cout<<x;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/05.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

참조는 별도 저장 공간이 필수는 아니다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** r=y가 재결합인가?

**해설:** 아니다. x에 값을 대입한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 참조와 값 범주

lvalue, xvalue, prvalue는 표현식의 값 범주다. T&는 일반적으로 lvalue에 결합하고 T&&는 rvalue에 결합한다. 이름 있는 rvalue reference 변수의 표현식은 lvalue다. std::move는 이동 자체가 아니라 xvalue로 변환한다. 임시 객체 수명 연장은 결합 문맥에 의존한다.

### 동작 모델

```mermaid
flowchart LR
    N0["표현식"]
    N1["값 범주"]
    N2["참조 결합"]
    N3["대상 객체"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int read(const int& x){return x;}
int update(int& x){return ++x;}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 AArch64 크로스 컴파일러를 설치하고 main 없이 번역한다.

```bash
sudo apt install g++-aarch64-linux-gnu
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용이며 실제 컴파일 출력이 아님):

```asm
// read
ldr w0,[x0]
ret
```

### CPU 실행 및 성능 분석

참조는 언어 수준에서 별도 객체가 아니며 ABI에서는 주소로 구현될 수 있다. 참조 결합은 대상의 유효한 수명을 보장하지 않는다.

### 난이도별 실습 및 해설

**초급:** int&& r=3;에서 표현식 r의 값 범주는?

해설: lvalue다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 참조는 언어 수준에서 별도 객체가 아니며 ABI에서는 주소로 구현될 수 있다. 참조 결합은 대상의 유효한 수명을 보장하지 않는다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** const 참조에 직접 결합한 임시 객체와 함수에서 반환한 지역 객체 참조를 비교하라.

해설: 직접 결합은 해당 조건에서 수명을 연장하지만 지역 객체 참조 반환은 dangling이다. 잘못된 참조를 역참조하지 않는다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 참조와 값 범주

lvalue reference와 rvalue reference는 결합 규칙이 다르다. 이름 있는 rvalue reference 변수의 표현식은 lvalue다. std::move는 값 범주를 변환하며 자체로 이동을 수행하지 않는다. 임시 객체 수명 연장에는 예외가 있다.

### 동작 모델

```mermaid
flowchart LR
    N0["표현식"]
    N1["값 범주"]
    N2["참조 결합"]
    N3["객체 접근"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
unsigned f(unsigned& x){return ++x;}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
ldr w1,[x0]
add w1,w1,#1
str w1,[x0]
mov w0,w1
ret
```

### CPU 실행 및 성능 분석

참조가 반드시 별도 저장 공간을 요구하는 것은 아니다. aliasing은 최적화에 영향을 줄 수 있다.

### 난이도별 실습 및 해설

**초급:** unsigned&& r=1;에서 표현식 r의 값 범주는?

해설: lvalue다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: 참조가 반드시 별도 저장 공간을 요구하는 것은 아니다. aliasing은 최적화에 영향을 줄 수 있다. 실제 출력에 근거해 기록한다.

**고급:** T&, const T&, T&& 오버로드에 변수와 std::move 결과를 전달한다.

해설: 비 const lvalue는 T&, const lvalue는 const T&, 비 const rvalue는 T&&가 일반적으로 선택된다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
