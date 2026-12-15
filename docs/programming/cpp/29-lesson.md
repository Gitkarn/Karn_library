# 29. 최적화

## 학습 목표

최적화의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

as-if 규칙은 관찰 가능한 동작을 보존하는 변환을 허용한다. UB를 이용한 최적화에 주의한다.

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
    std::array<int,4> a{1,2,3,4}; std::cout<<std::accumulate(a.begin(),a.end(),0);
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/29.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

벡터화, 인라이닝, 상수 전파를 어셈블리에서 확인한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** -O3가 항상 빠른가?

**해설:** 아니다. 코드 크기와 실제 워크로드에 따라 다르다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
