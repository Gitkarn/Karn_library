# 01. 타입과 초기화

## 학습 목표

값, 참조, const, 리스트 초기화를 이해합니다.

```cpp
#include <iostream>
int main() {
    int x{10};
    int& ref{x};
    const int& view{x};
    ref = 20;
    std::cout << view << '\n';
}
```

출력은 `20`입니다. `ref`는 x의 별칭이며 `view`는 해당 객체를 수정할 수 없는 접근 경로입니다. 원본 x가 불변이라는 뜻은 아닙니다.

리스트 초기화는 `int x{3.5};`와 같은 narrowing conversion을 허용하지 않습니다.

## CPU와 메모리 관점

참조가 별도 메모리를 반드시 차지하는 것은 아닙니다. 컴파일러는 관찰 가능한 동작을 유지하면서 참조를 제거할 수 있습니다. 참조의 유효성은 대상 객체의 수명에 의존합니다.

## 실습

`c++ -std=c++20 -Wall -Wextra examples/cpp/01.cpp -o cpp01`로 빌드합니다. `view = 30;`을 추가하면 왜 컴파일 오류가 발생하는지 설명해 보세요.

## 참고

- [C++ language reference](https://en.cppreference.com/w/cpp/language.html)
