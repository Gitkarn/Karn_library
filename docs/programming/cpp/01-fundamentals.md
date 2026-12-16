# 01. 타입과 초기화

## 학습 목표

타입과 초기화의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

리스트 초기화는 narrowing을 제한한다. auto는 초기화 식으로 타입을 추론한다.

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
    int x{10}; auto y=x; std::cout<<y;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/01.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

타입은 연산 및 객체 표현을 결정한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** int x{3.5}는?

**해설:** narrowing으로 컴파일 오류.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 타입과 초기화

기본 초기화, 값 초기화, 직접 초기화, 리스트 초기화는 서로 다른 규칙을 갖는다. 자동 저장 기간의 초기화되지 않은 int를 읽으면 C++20에서 UB가 발생할 수 있다. 리스트 초기화는 narrowing을 제한한다. auto는 일반적으로 최상위 const와 참조를 제거하며 decltype(auto)는 표현식의 decltype 규칙을 따른다.

### 동작 모델

```mermaid
flowchart LR
    N0["타입 추론"]
    N1["초기화 검사"]
    N2["객체 생성"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

```cpp
int f(){int x{42};return x;}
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
mov w0,#42
ret
```

### CPU 실행 및 성능 분석

상수 값은 실제 스택 슬롯 없이 레지스터 즉시값으로 표현될 수 있다. 객체의 추상적 존재와 물리 저장 공간은 구분한다.

### 난이도별 실습 및 해설

**초급:** int x{}의 값은?

해설: 0이다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 상수 값은 실제 스택 슬롯 없이 레지스터 즉시값으로 표현될 수 있다. 객체의 추상적 존재와 물리 저장 공간은 구분한다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** auto x=ref와 auto& x=ref의 수정 결과를 비교하라.

해설: 첫 번째는 값 복사, 두 번째는 원본에 대한 참조다. decltype으로 타입을 확인한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 타입과 초기화

초기화는 대입과 다르다. 기본 초기화된 지역 스칼라는 값을 읽기 전에 초기화해야 한다. 리스트 초기화는 narrowing을 제한한다. auto는 일반적으로 최상위 const와 참조를 제거하며 decltype(auto)는 decltype 규칙을 따른다.

### 동작 모델

```mermaid
flowchart LR
    N0["초기화 표현식"]
    N1["타입 추론 및 변환"]
    N2["객체 초기화"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

```cpp
int f(){int x{3};return x;}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mov w0,#3
ret
```

### CPU 실행 및 성능 분석

상수 전파로 객체의 물리적 저장 공간이 제거될 수 있다. 추상 기계의 객체와 실제 레지스터 배치를 구분한다.

### 난이도별 실습 및 해설

**초급:** int x{3.5};가 유효한가?

해설: narrowing으로 ill-formed다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: 상수 전파로 객체의 물리적 저장 공간이 제거될 수 있다. 추상 기계의 객체와 실제 레지스터 배치를 구분한다. 실제 출력에 근거해 기록한다.

**고급:** const int x=3; auto a=x; auto& b=x;의 타입을 static_assert로 확인한다.

해설: a는 int, b는 const int&다. std::is_same_v를 사용한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
