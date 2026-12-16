# 08. 객체 수명

## 학습 목표

객체 수명의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

저장 공간과 객체 수명은 다르다. 수명 종료 객체에 대한 참조 사용은 제한된다.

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
    std::string s="alive"; {std::string t=s; std::cout<<t;}
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/08.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

할당된 메모리가 남아 있어도 객체가 살아 있다는 뜻은 아니다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 지역 string의 c_str을 반환하면?

**해설:** 함수 종료 후 포인터가 무효가 된다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)

## 심화 교재: 객체 수명과 저장 공간

저장 공간 확보와 객체 수명 시작은 동일 개념이 아니다. 일반적으로 적절한 저장 공간과 초기화가 필요하며 클래스 객체의 수명은 소멸자 호출 시작 시 종료된다. implicit-lifetime 타입 등에는 별도 규칙이 있다. dangling 참조와 use-after-free를 구분한다.

### 동작 모델

```mermaid
flowchart LR
    N0["저장 공간"]
    N1["초기화"]
    N2["객체 사용"]
    N3["수명 종료"]
    N4["저장 공간 재사용"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

### 독립 컴파일러 실험

```cpp
struct S{int x;};
int f(){S s{7};return s.x;}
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
mov w0,#7
ret
```

### CPU 실행 및 성능 분석

as-if 규칙에 따라 객체 저장 공간이 제거될 수 있다. 객체 수명은 최적화와 alias 분석에 영향을 준다.

### 난이도별 실습 및 해설

**초급:** free 이후 포인터 값이 남으면 객체도 살아 있는가?

해설: 아니다.

**중급:** -O0과 -O2의 어셈블리에서 스택 접근, 분기, 호출을 비교하라.

해설: as-if 규칙에 따라 객체 저장 공간이 제거될 수 있다. 객체 수명은 최적화와 alias 분석에 영향을 준다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 정렬된 저장 공간에서 std::construct_at과 std::destroy_at을 사용하라.

해설: 적절한 크기와 정렬을 확보하고 생성 성공 후에만 파괴한다. 파괴 이후 객체 멤버를 읽지 않는다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)

## 심화 교재: 객체 수명과 저장 공간

객체 수명은 저장 공간의 존재와 구분된다. 클래스 객체는 초기화가 완료되면 수명이 시작되며 소멸자 호출 시작 시 수명이 끝난다. 생성 및 파괴 중에는 별도 접근 규칙이 적용된다. 임시 객체는 일반적으로 full-expression 끝에서 파괴된다.

### 동작 모델

```mermaid
flowchart LR
    N0["저장 공간 확보"]
    N1["초기화"]
    N2["객체 사용"]
    N3["파괴"]
    N4["공간 반환"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

### 독립 컴파일러 실험

```cpp
int f(){int x=3;return x;}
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

as-if 규칙에 따라 실제 메모리 할당이 제거될 수 있다. 수명 위반은 단순 주소 비교로 검출할 수 없다.

### 난이도별 실습 및 해설

**초급:** 지역 객체의 참조를 반환하면?

해설: 함수 종료 후 dangling reference가 된다.

**중급:** -O0과 -O2의 메모리 접근, 호출 및 반환을 비교한다.

해설: as-if 규칙에 따라 실제 메모리 할당이 제거될 수 있다. 수명 위반은 단순 주소 비교로 검출할 수 없다. 실제 출력에 근거해 기록한다.

**고급:** 생성/소멸 로그를 가진 객체로 임시 객체와 지역 객체의 파괴 순서를 확인한다.

해설: 지역 객체는 일반적으로 생성 역순으로 파괴된다. 임시 객체의 수명 연장은 결합 문맥별로 확인한다.

### 참고 자료

- [C++ 언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
