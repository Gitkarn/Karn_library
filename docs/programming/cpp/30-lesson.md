# 30. 프로파일링

## 학습 목표

프로파일링의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

벽시계, CPU 시간, 하드웨어 카운터는 서로 다른 정보를 제공한다. 반복 측정과 기준선 비교가 필요하다.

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
    auto a=std::chrono::steady_clock::now(); std::vector<int> v(10000,1); auto s=std::accumulate(v.begin(),v.end(),0); auto b=std::chrono::steady_clock::now(); std::cout<<s<<' '<<std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
    return 0;
}
```

저장소 루트에서 실행:

```bash
c++ -std=c++20 -pthread -Wall -Wextra examples/cpp/30.cpp -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

샘플링 프로파일과 계측의 오버헤드를 구분한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** IPC가 높으면 항상 실행 시간이 짧나?

**해설:** 아니다. 명령 수와 주파수도 영향을 준다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
