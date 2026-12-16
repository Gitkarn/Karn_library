# 10. 생성자

## 학습 목표

생성자의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

멤버는 초기화 리스트의 순서가 아니라 선언 순서로 초기화된다.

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
    struct S{int x; explicit S(int v):x(v){}}; S s{3}; std::cout<<s.x;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/10.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

초기화와 대입은 다른 연산이다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** explicit의 효과는?

**해설:** 의도하지 않은 암시적 변환을 제한한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 생성자와 초기화 순서

기반 클래스와 멤버는 초기화 리스트의 표기 순서가 아니라 언어가 정한 순서로 초기화된다. 비정적 멤버는 선언 순서다. explicit은 해당 생성자의 암시적 변환 사용을 제한한다. 생성 중 예외가 발생하면 이미 완성된 서브객체가 파괴된다.

```mermaid
flowchart LR
    A["Storage"] --> B["Virtual bases"]
    B --> C["Direct bases"]
    C --> D["Members in declaration order"]
    D --> E["Constructor body"]
```

가상 기반 클래스 초기화는 most-derived 객체의 생성자가 담당한다.

### 독립 컴파일러 실험

```cpp
struct S {
    int x;
    explicit S(int v) : x(v) {}
};
int f(int x) { return S{x}.x; }
```

대표 AArch64 명령 조각 (실제 컴파일 출력 아님):

```asm
ret
```

입력과 반환이 같은 레지스터를 사용하고 임시 객체가 제거되면 ret만 남을 수 있다. 생성자 호출이 항상 런타임 비용을 의미하지 않는다.

### 난이도별 실습 및 해설

**초급:** 멤버 초기화 리스트 순서를 바꾸면 실제 초기화 순서도 바뀌는가? 아니다. 선언 순서다.

**중급:** -O0과 -O2에서 생성자 호출 및 스택 슬롯을 비교한다. 객체의 추상적 존재와 물리 저장 공간을 구분한다.

**고급:** 두 멤버 중 하나가 다른 멤버에 의존하는 클래스를 설계하고 -Wreorder로 확인한다. 의존 대상 멤버를 먼저 선언하고 초기화 리스트도 선언 순서로 작성한다. 초기화되지 않은 멤버를 읽지 않는다.

### 어셈블리 재현 방법

lab.cpp로 저장하고 AArch64 크로스 컴파일러로 번역한다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)

## 심화 교재: 생성자와 초기화 순서

가상 기반 클래스, 직접 기반 클래스, 비정적 멤버, 생성자 본체 순으로 초기화된다(해당 요소가 존재하는 경우). 멤버는 초기화 리스트 순서가 아니라 선언 순서를 따른다. explicit은 일부 암시적 변환을 제한한다. C++17 이후 특정 prvalue 문맥은 복사/이동 없이 직접 초기화된다.

```mermaid
flowchart LR
    A["Storage"] --> B["Base classes"]
    B --> C["Members in declaration order"]
    C --> D["Constructor body"]
```

```cpp
struct S {
    int x;
    explicit S(int v) : x(v) {}
};
int f(int x) { return S{x}.x; }
```

대표 AArch64 명령 조각 (설명용):
```asm
ret
```

인자와 반환값이 w0에 위치하는 ABI에서 객체 저장 공간과 생성자 호출이 제거될 수 있다. 관찰 가능한 부작용은 보존되어야 한다.

**초급:** 초기화 리스트 순서를 바꾸면 멤버 초기화 순서도 바뀌는가? 아니다. 선언 순서다.

**중급:** -Wreorder를 사용해 초기화 순서 문제를 검출한다. 멤버 의존성을 선언 순서에 맞춘다.

**고급:** explicit 생성자에 대해 S s{1}과 S s=1을 비교한다. 직접 리스트 초기화는 가능하지만 이 예제의 복사 초기화는 불가능하다. 컴파일 실패 예제는 정상 실행 테스트와 분리한다.

### 어셈블리 재현

위 함수를 lab.cpp로 저장하고 AArch64 크로스 컴파일러로 번역한다. 명령 조각은 실제 컴파일 출력이 아니다.

```bash
aarch64-linux-gnu-g++ -std=c++20 -O0 -S lab.cpp -o O0.s
aarch64-linux-gnu-g++ -std=c++20 -O2 -S lab.cpp -o O2.s
diff -u O0.s O2.s || true
```

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
