# 28. 메모리 모델

## 학습 목표

메모리 모델의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

happens-before 관계로 가시성과 데이터 경쟁을 설명한다. release/acquire는 해당 값을 읽는 경우 동기화할 수 있다.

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
    int data=0; std::atomic<bool> ready{false}; std::jthread t([&]{data=42;ready.store(true,std::memory_order_release);}); while(!ready.load(std::memory_order_acquire)) std::this_thread::yield(); std::cout<<data;
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/28.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

언어 메모리 모델과 ISA 메모리 순서는 구분해야 한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** ready를 relaxed로 바꾸면?

**해설:** data 접근의 happens-before가 보장되지 않는다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
