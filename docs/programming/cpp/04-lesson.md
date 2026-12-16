# 04. 오버로딩

## 학습 목표

오버로딩의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

같은 이름의 함수 후보 중 변환 순위로 최적 후보를 선택한다. 반환 타입만으로 오버로드할 수 없다.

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
    struct F{int operator()(int x){return x;} double operator()(double x){return x;}}; std::cout<<F{}(3);
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/04.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

오버로드 선택은 일반적으로 컴파일 시점이다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 3.0은 어느 후보인가?

**해설:** double 후보가 정확히 일치한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 오버로딩과 이름 맹글링

오버로드 해석은 후보 수집, viable 후보 검사, 변환 순위 비교를 거친다. 반환 타입만으로 오버로드할 수 없다. 기본 인자나 사용자 정의 변환 때문에 모호성이 발생할 수 있다. 이름 맹글링은 ABI의 구현 방식이다.

### 동작 모델

```mermaid
flowchart LR
    N0["후보 수집"]
    N1["변환 순위"]
    N2["최적 후보"]
    N3["심볼"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int f(int x){return x;}
double f(double x){return x;}
int call(){return f(3);}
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
mov w0,#3
ret
```

### CPU 실행 및 성능 분석

오버로드 선택은 컴파일 시간에 수행된다. 일반 오버로드는 가상 호출과 달리 런타임 디스패치를 요구하지 않는다.

### 난이도별 실습 및 해설

**초급:** f(3.0)은 어느 함수를 선택하는가?

해설: double 버전이다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 오버로드 선택은 컴파일 시간에 수행된다. 일반 오버로드는 가상 호출과 달리 런타임 디스패치를 요구하지 않는다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** nm -C로 두 함수 심볼을 확인하고 모호한 호출을 만들어라.

해설: 서로 다른 매개변수 타입의 심볼을 확인한다. 모호한 호출은 별도 실패 실험으로 컴파일한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 오버로딩과 이름 맹글링

오버로드 해석은 후보 수집, viable 후보 판정, 변환 순위 비교를 거친다. 반환 타입만으로는 일반 함수를 오버로드할 수 없다. 이름 맹글링은 ABI 구현 방식이지 언어 표준이 정한 형식은 아니다.

### 동작 모델

```mermaid
flowchart LR
    N0["후보 집합"]
    N1["변환 가능성"]
    N2["최적 후보"]
    N3["호출"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int f(int x){return x;} double f(double x){return x;}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
ret
```

### CPU 실행 및 성능 분석

정수와 부동소수점 인자 및 반환 레지스터가 다를 수 있다. 두 함수 모두 인자를 그대로 반환하므로 ret만 남을 수 있다.

### 난이도별 실습 및 해설

**초급:** f(1)과 f(1.0)은 어느 후보인가?

해설: 각각 int와 double의 exact match다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: 정수와 부동소수점 인자 및 반환 레지스터가 다를 수 있다. 두 함수 모두 인자를 그대로 반환하므로 ret만 남을 수 있다. 실제 출력에 근거해 기록한다.

**고급:** nm -C로 오버로드 심볼을 확인하고 f(1u)의 모호성을 조사한다.

해설: unsigned에서 int와 double로의 변환은 둘 다 conversion rank이며 이 후보 집합에서는 모호하다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
