# 02. 연산자와 변환

## 학습 목표

연산자와 변환의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

정수 승격 후 usual arithmetic conversions가 적용된다. signed overflow는 정의되지 않은 동작이다. 변환 후 결과 타입이 unsigned인 덧셈·뺄셈·곱셈은 그 타입의 범위로 모듈러 연산이다. 그러나 `uint16_t`처럼 int보다 좁은 unsigned 타입은 int로 승격되므로 곱셈이 signed overflow(정의되지 않은 동작)가 될 수 있다.

## 실행 예제

```c
--8<-- "examples/c/02.c"
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/02.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

정수 나눗셈은 부동소수점 나눗셈과 다른 명령 및 비용을 가질 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** -1과 1u를 비교하면?

**해설:** 일반적인 동일 rank int/unsigned에서는 -1이 unsigned로 변환되어 더 크다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 표준과 입력이 결과를 하나로 결정하는 정의된 프로그램은 최적화 수준을 바꿔도 관찰 가능한 결과가 같아야 한다. 평가 순서처럼 표준이 여러 결과를 허용하는 지점이나 부동소수점 축약(`-ffp-contract`) 같은 옵션이 허용하는 차이는 달라질 수 있다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 정수 변환과 산술

char와 short는 일반적으로 int로 승격된다. int가 원래 타입의 모든 값을 표현하지 못하면 unsigned int로 승격된다. 이후 공통 타입을 결정한다. signed overflow와 0으로 나누기는 UB다.

### 동작 모델

```mermaid
flowchart LR
    N0["피연산자"]
    N1["정수 승격"]
    N2["공통 타입"]
    N3["연산"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
unsigned div8(unsigned x){return x/8u;}
```

위 코드를 lab.c로 저장하고 Ubuntu/WSL에서 실행한다. AArch64 크로스 컴파일러가 필요하다.

```bash
sudo apt install gcc-aarch64-linux-gnu
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표적인 AArch64 명령 조각 (설명용이며 실제 컴파일 출력은 아님; 레이블과 레지스터 배치는 예시):

```asm
lsr w0,w0,#3
ret
```

### CPU 실행 및 성능 분석

unsigned 상수 나눗셈은 시프트로 구현할 수 있다. signed 나눗셈은 0 방향 절삭을 만족해야 하므로 음수 보정이 필요할 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** -9/8은?

해설: -1. 0 방향으로 절삭한다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: unsigned 상수 나눗셈은 시프트로 구현할 수 있다. signed 나눗셈은 0 방향 절삭을 만족해야 하므로 음수 보정이 필요할 수 있다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** signed div8을 추가하고 -O2 결과에서 음수 보정 명령을 찾아라.

해설: 산술 시프트만 사용하면 -9는 -2가 될 수 있어 보정이 필요하다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
