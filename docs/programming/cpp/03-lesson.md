# 03. 함수

## 학습 목표

함수의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

값 전달은 독립적인 매개변수를 만들고 참조 전달은 원본에 접근한다.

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
    auto f=[](int x){return x+1;}; std::cout<<f(3);
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/03.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

ABI와 인라이닝이 호출 비용에 영향을 준다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 값 매개변수 수정은 원본을 바꾸나?

**해설:** 일반적으로 아니다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 함수와 전달 방식

값 전달은 매개변수 객체를 초기화한다. 참조 전달은 기존 객체에 결합한다. const 참조는 복사를 피할 수 있지만 작은 값 타입은 값 전달이 유리할 수 있다. ABI는 언어 의미와 별개로 레지스터 및 메모리 전달 규칙을 정한다.

### 동작 모델

```mermaid
flowchart LR
    N0["호출자"]
    N1["매개변수 초기화"]
    N2["함수 본체"]
    N3["반환"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
void inc(int& x){++x;}
int plus_one(int x){return x+1;}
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
// inc
ldr w1,[x0]
add w1,w1,#1
str w1,[x0]
ret
```

### CPU 실행 및 성능 분석

AAPCS64에서 참조는 일반적으로 주소로 전달된다. 인라이닝은 메모리 접근을 제거할 수 있다. signed 덧셈은 표현 가능한 입력을 전제로 한다.

### 난이도별 실습 및 해설

**초급:** 값 전달 함수에서 x를 수정하면 원본은?

해설: 변하지 않는다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: AAPCS64에서 참조는 일반적으로 주소로 전달된다. 인라이닝은 메모리 접근을 제거할 수 있다. signed 덧셈은 표현 가능한 입력을 전제로 한다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 작은 구조체와 큰 구조체를 값/const 참조로 전달해 비교하라.

해설: ABI 분류와 인라이닝 여부를 먼저 확인한다. 참조가 항상 빠르다고 단정하지 않는다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 함수와 인자 전달

값 전달은 매개변수 객체를 초기화한다. 참조 전달은 기존 객체에 결합한다. 큰 객체의 값 전달 비용은 복사 생략, 이동, ABI에 따라 달라진다. const 참조도 aliasing 가능성이 있다.

### 동작 모델

```mermaid
flowchart LR
    N0["호출자"]
    N1["인자 초기화 또는 결합"]
    N2["함수 실행"]
    N3["반환"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
void inc(unsigned& x){++x;}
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
ret
```

### CPU 실행 및 성능 분석

AAPCS64에서 참조는 일반적으로 주소로 전달된다. 인라이닝으로 메모리 접근이 제거될 수도 있다.

### 난이도별 실습 및 해설

**초급:** 값 전달로 바꾸면 원본이 수정되는가?

해설: 아니다. 매개변수만 수정된다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: AAPCS64에서 참조는 일반적으로 주소로 전달된다. 인라이닝으로 메모리 접근이 제거될 수도 있다. 실제 출력에 근거해 기록한다.

**고급:** 작은 trivial 구조체와 큰 구조체의 값/참조 전달을 별도 번역 단위에서 비교한다.

해설: 인자 레지스터, 간접 전달, 복사 코드 및 인라이닝 여부를 확인한다. 참조가 항상 빠르지는 않다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
