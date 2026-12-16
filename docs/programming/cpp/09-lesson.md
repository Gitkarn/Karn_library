# 09. 클래스

## 학습 목표

클래스의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

클래스는 상태와 연산을 묶고 접근 제어로 불변식을 유지한다.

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
    class Counter{int n=0; public: void inc(){++n;} int get()const{return n;}}; Counter c; c.inc(); std::cout<<c.get();
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/09.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

일반 멤버 함수는 객체마다 복제될 필요가 없다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** private의 목적은?

**해설:** 외부에서 불변식을 깨는 직접 접근을 제한한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 클래스와 불변식

class와 struct의 핵심 차이는 기본 접근 지정자 및 기본 상속 접근이다. 비정적 멤버 함수는 객체에 대한 this를 갖는다. 캡슐화는 불변식 유지에 사용한다. 클래스 레이아웃은 표준과 ABI에 의존하며 모든 클래스가 standard-layout은 아니다.

```mermaid
flowchart LR
    A["Object state"] --> B["Member function"]
    B --> C["Invariant check"]
    C --> D["State update"]
```

### 독립 컴파일러 실험

```cpp
class Counter {
    unsigned x = 0;
public:
    unsigned get() const { return x; }
    void inc() { ++x; }
};
unsigned read(const Counter& c) { return c.get(); }
```

대표 AArch64 명령 조각 (실제 컴파일 출력 아님):

```asm
ldr w0,[x0]
ret
```

단순 멤버 함수는 인라인되어 직접 load로 바뀔 수 있다. 접근 지정자는 런타임 접근 검사 명령을 의미하지 않는다.

### 난이도별 실습 및 해설

**초급:** private 멤버 접근은 CPU가 검사하는가? 일반적인 C++ 접근 제어는 컴파일 시간 규칙이다.

**중급:** -O0과 -O2에서 get 호출이 제거되는지 확인한다. 인라이닝과 직접 load 여부를 실제 출력으로 확인한다.

**고급:** 최댓값을 넘지 않는 Counter를 구현하고 경계값 테스트를 작성한다. 증가 전 범위를 검사하고 실패 정책을 명시한다. 초기 상태, 최댓값 직전, 최댓값을 테스트한다.

### 어셈블리 재현 방법

lab.cpp로 저장하고 AArch64 크로스 컴파일러로 번역한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)

## 심화 교재: 클래스와 불변식

클래스는 상태와 연산을 묶는다. private은 컴파일 시간 접근 제어이며 메모리 보호 기능이 아니다. 비정적 멤버 함수에는 암시적 객체 매개변수가 있다. 표준 레이아웃 여부에 따라 객체 배치 관련 보장이 달라진다.

```mermaid
flowchart LR
    A["Object state"] --> B["Member function"]
    B --> C["Invariant check"]
    C --> A
```

```cpp
class C {
    int x = 0;
public:
    int get() const { return x; }
};
int f(const C& c) { return c.get(); }
```

대표 AArch64 명령 조각 (설명용):
```asm
ldr w0,[x0]
ret
```

일반적인 ABI에서 첫 int 멤버를 직접 load할 수 있다. 인라인 getter는 호출 비용이 제거될 수 있다.

**초급:** const 멤버 함수가 모든 외부 상태 변경을 금지하는가? 아니다. mutable 멤버나 외부 객체 변경은 가능하다.

**중급:** getter의 -O0/-O2 출력을 비교한다. 실제 호출 및 load 여부를 확인한다.

**고급:** 범위가 제한된 카운터 클래스를 설계한다. 생성자와 변경 함수에서 입력 범위를 검사하고 모든 공개 연산 후 불변식이 유지되는지 테스트한다.

### 어셈블리 재현

위 함수를 lab.cpp로 저장하고 AArch64 크로스 컴파일러로 번역한다. 명령 조각은 실제 컴파일 출력이 아니다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
