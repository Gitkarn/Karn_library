# 03. 조건문

## 학습 목표

조건문의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

if는 0을 거짓으로 판단한다. &&와 ||는 단락 평가하며 switch는 정수 계열 값으로 분기한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=3; if(x>0 && x<5) puts("yes");
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/03.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

분기 예측 실패는 파이프라인 재시작 비용을 유발할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** x가 0일 때 x && 10/x는 안전한가?

**해설:** 오른쪽이 평가되지 않으므로 안전하다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
