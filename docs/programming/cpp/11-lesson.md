# 11. 소멸자

## 학습 목표

소멸자의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

자동 객체는 스코프 종료 시 역순으로 파괴된다. 다형적 기반 포인터로 삭제하려면 적절한 가상 소멸자가 필요하다.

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
    struct S{~S(){std::cout<<"destroy";}}; {S s;}
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/11.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

소멸자는 자원 반환 경로를 구현한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 소멸자에서 예외를 던져도 되나?

**해설:** 특히 스택 풀기 중에는 terminate 위험이 있어 피한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
