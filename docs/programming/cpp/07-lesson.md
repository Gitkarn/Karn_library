# 07. 스코프

## 학습 목표

스코프의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

블록 스코프와 이름 탐색은 객체 수명과 별개다. 내부 이름이 외부 이름을 가릴 수 있다.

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
    int x=1; {int x=2; std::cout<<x;} std::cout<<x;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/07.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

스코프 종료는 자동 객체 파괴와 관련된다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 출력은?

**해설:** 21.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 스코프와 이름 탐색

블록 스코프, 클래스 스코프, 네임스페이스 스코프는 이름 탐색에 영향을 준다. 이름 가림은 다른 객체의 수명을 종료하지 않는다. unqualified lookup과 qualified lookup을 구분한다. ADL은 함수 인자 타입의 연관 네임스페이스 등을 고려한다.

### 동작 모델

```mermaid
flowchart LR
    N0["이름 사용"]
    N1["이름 탐색"]
    N2["선언 선택"]
    N3["코드 생성"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int f(){int x=1;{int x=2;return x;} }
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
mov w0,#2
ret
```

### CPU 실행 및 성능 분석

이름 탐색은 컴파일 시간에 결정되며 스코프 자체가 CPU 명령을 요구하지 않는다. 최적화로 사용되지 않는 객체는 제거될 수 있다.

### 난이도별 실습 및 해설

**초급:** 내부 x가 외부 x를 가리면 외부 객체는 파괴되는가?

해설: 아니다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: 이름 탐색은 컴파일 시간에 결정되며 스코프 자체가 CPU 명령을 요구하지 않는다. 최적화로 사용되지 않는 객체는 제거될 수 있다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** -Wshadow로 가림을 탐지하고 네임스페이스 한정 이름으로 모호성을 제거하라.

해설: 경고는 이름 가림을 찾는 보조 수단이다. :: 또는 namespace::로 의도한 선언을 선택한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 스코프와 이름 탐색

블록, 클래스, 네임스페이스 스코프는 이름 탐색에 영향을 준다. 이름 가림과 객체 수명은 별개다. ADL은 인자 타입의 연관 네임스페이스를 고려한다. using directive는 이름 충돌 가능성을 높인다.

### 동작 모델

```mermaid
flowchart LR
    N0["이름 사용"]
    N1["스코프 탐색"]
    N2["선언 선택"]
    N3["코드 생성"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```cpp
int f(){int x=1;{int x=2;return x;}}
```

lab.cpp로 저장한다. Ubuntu/WSL에서 g++-aarch64-linux-gnu 설치 후 실행한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mov w0,#2
ret
```

### CPU 실행 및 성능 분석

이름 탐색은 컴파일 시간에 이루어진다. 최적화 후 지역 객체가 사라질 수 있다.

### 난이도별 실습 및 해설

**초급:** 내부 x가 외부 x를 가리면 외부 객체가 파괴되는가?

해설: 아니다. 이름 가시성만 변경된다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: 이름 탐색은 컴파일 시간에 이루어진다. 최적화 후 지역 객체가 사라질 수 있다. 실제 출력에 근거해 기록한다.

**고급:** -Wshadow로 가림을 검출하고 네임스페이스 함수의 qualified call과 ADL을 비교한다.

해설: 가림 경고는 컴파일러 옵션에 의존한다. qualified call은 일반적으로 ADL을 수행하지 않는다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
