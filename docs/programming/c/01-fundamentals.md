# 01. 자료형과 변수

## 학습 목표

객체의 타입, 값, 크기, 주소를 구분하고 초기화의 의미를 이해합니다.

```c
#include <stdio.h>
int main(void) {
    int x = 10;
    int *p = &x;
    printf("value=%d, size=%zu\n", *p, sizeof x);
    printf("address=%p\n", (void *)p);
    return 0;
}
```

`int`는 정수 타입, `&x`는 주소, `*p`는 해당 객체에 대한 역참조입니다. `sizeof`는 바이트 단위 크기를 반환합니다. C의 바이트는 반드시 8비트인 것은 아니며 `CHAR_BIT`로 확인할 수 있습니다.

## CPU와 메모리 관점

지역 변수는 흔히 스택에 배치되지만 언어 표준이 이를 강제하지는 않습니다. 최적화된 코드는 값을 레지스터에 유지하거나 객체 자체를 제거할 수 있습니다. 주소를 출력하는 예제에서는 객체의 주소가 관찰 가능합니다.

## 실습

`cc -std=c17 -Wall -Wextra examples/c/01.c -o c01`로 빌드합니다. `int`를 `long`으로 변경하고 출력 형식도 `%ld`로 바꾸어 크기를 비교하세요.

## 참고

- [C language reference](https://en.cppreference.com/w/c/language.html)
