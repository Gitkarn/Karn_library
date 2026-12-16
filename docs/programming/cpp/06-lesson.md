# 06. 포인터

## 학습 목표

포인터의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

nullptr는 널 포인터 리터럴이다. 포인터는 재대입 가능하며 유효한 객체 범위에서만 역참조한다.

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
    int x=7; int* p=&x; if(p) std::cout<<*p;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/06.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

포인터 추적은 캐시 미스를 유발할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** nullptr 역참조는?

**해설:** 정의되지 않은 동작.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 포인터와 소유권 계약

포인터는 주소 또는 null 등의 값을 표현한다. null 검사만으로 대상 수명, 범위, 정렬을 확인할 수 없다. 포인터 산술은 동일 배열과 one-past 범위에서 정의된다. raw pointer는 소유권을 자체적으로 표현하지 않으므로 API 계약이 필요하다.

### 동작 모델

```mermaid
flowchart LR
    N0["포인터"]
    N1["null 검사"]
    N2["유효 대상"]
    N3["load"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int read_or_zero(const int* p){return p?*p:0;}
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
cbz x0,zero
ldr w0,[x0]
ret
zero:
mov w0,#0
ret
```

### CPU 실행 및 성능 분석

조건 분기와 메모리 접근의 가능한 형태다. 컴파일러는 유효하지 않은 주소를 자동으로 검증하지 않는다.

### 난이도별 실습 및 해설

**초급:** one-past 포인터를 역참조해도 되는가?

해설: 안 된다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 조건 분기와 메모리 접근의 가능한 형태다. 컴파일러는 유효하지 않은 주소를 자동으로 검증하지 않는다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 배열 API를 포인터와 길이에서 std::span으로 변경하라.

해설: span은 연속 범위와 길이를 표현하지만 소유하지 않으며 C++20 operator[]가 자동 범위 검사를 보장하지 않는다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 포인터와 비소유 접근

nullptr는 null pointer literal이다. 포인터가 null이 아니라도 유효 수명과 정렬, 접근 타입을 만족해야 한다. 포인터 산술은 동일 배열과 one-past 범위에 제한된다. 소유권은 raw pointer 타입만으로 결정되지 않는다.

### 동작 모델

```mermaid
flowchart LR
    N0["포인터"]
    N1["null 검사"]
    N2["유효 객체 접근"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

```cpp
int f(const int*p){return p?*p:0;}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
cbz x0,zero
ldr w0,[x0]
ret
zero:
mov w0,#0
ret
```

### CPU 실행 및 성능 분석

null 검사는 dangling pointer를 검출하지 않는다. 포인터 추적은 load 의존성을 만들 수 있다.

### 난이도별 실습 및 해설

**초급:** delete 후 포인터를 nullptr로 설정하면 모든 alias도 안전해지는가?

해설: 아니다. 다른 포인터는 dangling 상태일 수 있다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: null 검사는 dangling pointer를 검출하지 않는다. 포인터 추적은 load 의존성을 만들 수 있다. 실제 출력에 근거해 기록한다.

**고급:** 배열과 연결 리스트 순회를 비교하고 소유권 계약을 작성한다.

해설: 동일 작업량을 유지하고 수명, nullable 여부, 범위와 할당 배치를 명시한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
