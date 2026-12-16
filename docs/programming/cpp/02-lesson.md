# 02. const와 constexpr

## 학습 목표

const와 constexpr의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

const는 해당 접근 경로에서 수정을 제한한다. constexpr 변수는 상수 표현식으로 초기화한다.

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
    constexpr int n=4; std::array<int,n> a{}; std::cout<<a.size();
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/02.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

상수 전파는 최적화이며 constexpr와 동일하지 않다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** const가 항상 컴파일 시간 상수인가?

**해설:** 아니다. 런타임 값으로 초기화할 수 있다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: const와 constexpr

const는 해당 접근 경로에서 수정할 수 없음을 뜻하며 반드시 컴파일 시간 상수는 아니다. constexpr 함수는 조건을 만족하면 상수 평가가 가능하지만 모든 호출이 상수 평가되는 것은 아니다. consteval은 즉시 함수 호출에 상수 평가를 요구한다. constinit은 정적 또는 스레드 저장 기간 변수의 정적 초기화를 요구한다.

### 동작 모델

```mermaid
flowchart LR
    N0["함수 호출"]
    N1["상수 평가 가능성"]
    N2["상수 또는 런타임 코드"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

```cpp
constexpr unsigned sq(unsigned x){return x*x;}
unsigned fixed(){return sq(4);}
unsigned runtime(unsigned x){return sq(x);}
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
mov w0,#16
ret
// runtime의 가능한 명령
mul w0,w0,w0
ret
```

### CPU 실행 및 성능 분석

상수 평가와 최적화는 구분한다. constexpr 변수 초기화는 언어 요구이며 일반 함수도 최적화로 상수 접힘이 가능하다.

### 난이도별 실습 및 해설

**초급:** const int x=runtime_input;은 항상 상수 표현식인가?

해설: 아니다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 상수 평가와 최적화는 구분한다. constexpr 변수 초기화는 언어 요구이며 일반 함수도 최적화로 상수 접힘이 가능하다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** constexpr, consteval, 일반 함수의 호출 가능성을 비교하라.

해설: 런타임 입력에 대한 consteval 호출은 일반적으로 ill-formed이며 constexpr 함수는 런타임 호출이 가능하다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: const와 constexpr

const는 해당 접근 경로를 통한 수정을 제한한다. constexpr 변수는 상수 초기화가 필요하다. constexpr 함수는 런타임에도 호출될 수 있으며 consteval은 즉시 함수 호출에 상수 평가를 요구한다.

### 동작 모델

```mermaid
flowchart LR
    N0["입력"]
    N1["상수 표현식 판정"]
    N2["상수 평가 또는 런타임"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

```cpp
constexpr unsigned sq(unsigned x){return x*x;} unsigned f(){return sq(4);}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mov w0,#16
ret
```

### CPU 실행 및 성능 분석

상수 평가와 최적화의 상수 전파는 서로 다른 개념이다. 런타임 인자에는 mul이 남을 수 있다.

### 난이도별 실습 및 해설

**초급:** constexpr 함수는 항상 컴파일 시 실행되는가?

해설: 아니다. 상수 표현식이 필요한 문맥인지에 따라 다르다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: 상수 평가와 최적화의 상수 전파는 서로 다른 개념이다. 런타임 인자에는 mul이 남을 수 있다. 실제 출력에 근거해 기록한다.

**고급:** constexpr, consteval, 일반 함수에 런타임 인자를 전달하는 경우를 비교한다.

해설: consteval의 일반적인 즉시 호출에는 상수 표현식이 필요하다. 컴파일 실패 예제는 별도로 보관한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
