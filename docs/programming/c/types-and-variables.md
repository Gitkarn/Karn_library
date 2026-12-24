# 01. 자료형과 변수

## 학습 목표

- 음수를 담는 값, 개수, 큰 누계를 구분해 정수 타입과 초기값을 선택한다.
- `sizeof`가 세는 C 바이트와 `CHAR_BIT`가 나타내는 바이트당 비트 수를 구분한다.
- 간단한 AArch64 함수에서 인자 레지스터, 계산 결과, 반환 명령을 찾아본다.

## 핵심 개념

선언 `int change = -3;`은 이름, 타입, 초기값을 정한다. `unsigned int count = 12u;`는 음수가 없는 개수이고, `unsigned long total = 3000000000UL;`은 C17이 보장하는 최소 범위로도 충분한 누계다. `u`는 unsigned, `UL`은 unsigned long 상수에 사용할 수 있는 접미사다. 초기화 없이 선언한 자동 객체는 이 예제처럼 읽기 전에 값을 넣어야 한다.

`sizeof`는 C 바이트 단위의 크기를 `size_t`로 반환한다. `sizeof(unsigned char)`는 항상 `1`, `CHAR_BIT`는 최소 `8`이다. 따라서 `unsigned char`에 `255`를 담을 수 있지만, `255`가 그 타입의 최댓값인지는 구현이 정한다.

## 실행 예제

첫 두 줄에 출력할 네 값과 마지막 줄의 `sizeof marker`, `CHAR_BIT >= 8` 결과를 적어 보자. 어느 결과가 `sizeof(int)`를 알 필요 없이 정해지는가?

```c
--8<-- "examples/c/01.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/01.c -o "$lab_dir/types"
"$lab_dir/types"
```

```text
--8<-- "examples/c/expected/01.txt"
```

`%d`, `%u`, `%lu`, `%zu`는 각각 예제에서 넘기는 `int`, `unsigned int`, `unsigned long`, `size_t`에 맞춘다. `marker`의 값에는 영향을 주지 않으면서 `%u`에 정확한 타입을 전달하도록 명시적으로 변환한다.

## 시스템 및 CPU 관점

C의 변수는 값을 표현하는 객체다. 기계어에서 그 값은 메모리에 놓일 수도, 레지스터에만 남을 수도, 최적화 중 상수로 대체될 수도 있다. C 타입의 규칙과 기계어에서 관찰한 배치를 따로 기록한다.

## 실습 및 해설

**최소 보장과 현재 구현의 값 비교.** `cp examples/c/01.c "$lab_dir/types-lab.c"`로 복사한다. 사본에서 `marker = 255`를 `marker = UCHAR_MAX`로 바꾸고 두 번째 출력 뒤에 다음 한 줄을 추가한다. 위 빌드 명령의 소스 경로를 사본으로 바꾸어 실행한다.

```c
    printf("max marker: %d, int bytes: %zu\n", marker == UCHAR_MAX, sizeof change);
```

`max marker`는 항상 `1`이다. `int bytes`는 실행 환경에서 확인한 값이며, `marker bytes=1`은 그대로다. `UCHAR_MAX`는 해당 구현의 최댓값이고 `255`는 최소로 보장되는 최댓값이다.

## 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [C17 투표 초안 N2176 §5.2.4.2.1, §6.2.5, §6.4.4.1, §6.5.3.4, §6.7.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 객체 표현과 정수 타입

### 동작 모델

1. C의 타입과 범위에 따라 값이 표현 가능한지 판단한다.
2. 컴파일러는 대상의 ABI에서 함수 인자와 반환값을 전달할 위치를 정한다. ABI는 컴파일된 코드끼리 호출할 때 따르는 규약이다.
3. 생성된 어셈블리에서 그 위치의 레지스터와 명령을 확인한다.

### 독립 컴파일러 실험

아래 함수를 `"$lab_dir/add.c"`에 저장한다. 표준 헤더 없이 함수 하나를 번역하므로 링크할 실행 파일이나 대상 시스템의 C 라이브러리가 필요 없다.

```c
unsigned add_values(unsigned left, unsigned right) {
    return left + right;
}
```

다음은 이미 사용할 수 있는 컴파일러에 따라 고르는 명령이다. `-S`는 어셈블리 텍스트에서 멈춘다.

- Linux AArch64에서 대상이 AArch64인 GCC 또는 Clang이면 `cc -std=c17 -O2 -S "$lab_dir/add.c" -o "$lab_dir/add.s"`를 사용한다.
- x86-64 Linux나 Windows의 x86-64 WSL에 AArch64 GNU 크로스 컴파일러가 있으면 `aarch64-linux-gnu-gcc -std=c17 -O2 -S "$lab_dir/add.c" -o "$lab_dir/add.s"`를 사용한다. AArch64 Linux용 Clang 크로스 대상은 `clang --target=aarch64-linux-gnu -std=c17 -O2 -S "$lab_dir/add.c" -o "$lab_dir/add.s"`로 지정할 수 있다.
- macOS에서 Apple Clang을 쓴다면 macOS arm64 대상에 `clang -arch arm64 -std=c17 -O2 -S "$lab_dir/add.c" -o "$lab_dir/add.s"`를 사용한다. 함수 라벨은 `_add_values`로 보일 수 있고, Linux용 어셈블리 지시문과 다를 수 있다.

호스트 `cc`만 있는 경우에도 아래 명령으로 대상 기계의 어셈블리를 만들 수 있다. x86-64에서는 AArch64 레지스터 이름 대신 해당 대상의 이름을 찾는다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 -S "$lab_dir/add.c" -o "$lab_dir/add-host.s"
```

### CPU 실행 및 성능 분석

AArch64의 `x0`과 `w0`는 같은 범용 레지스터의 64비트 보기와 하위 32비트 보기다. AAPCS64에서 이 예제와 같은 32비트 정수 인자 두 개는 `w0`, `w1`로 받고 결과는 `w0`로 돌려준다. 주석과 레이블을 빼면 최적화한 어셈블리에 다음과 같은 명령이 나타날 수 있다.

```asm
add w0, w0, w1
ret
```

`add`의 첫 피연산자는 결과를 쓸 곳, 뒤의 두 피연산자는 더할 값이다. `w0`에 결과를 쓰면 대응하는 `x0`의 상위 32비트는 0이 된다. `ret`는 호출자에게 돌아간다. 이 명령의 모양은 대상과 최적화의 관찰 결과다. C17이 보장하는 unsigned 덧셈은 해당 타입의 최댓값에 1을 더한 수를 기준으로 하는 모듈러 연산이다. 두 매개변수와 반환형을 `int`로 바꿔도 AArch64에서 같은 `add`가 나올 수 있다. 그러나 C17에서 부호 있는 합이 결과 타입의 범위를 벗어나면 동작이 정의되지 않는다. 기계어에 같은 명령이 보인다는 사실로 C 프로그램의 결과를 예측할 수 없다. [18. 정의되지 않은 동작](undefined-behavior.md)에서 범위를 먼저 검사하는 방법을 다룬다.

### 난이도별 실습 및 해설

**상수로 더하는 값과 인자로 더하는 값 비교.** 위 파일에서 매개변수 `unsigned right`를 지우고 본문의 `right`를 `1u`로 바꾼다. 같은 `-S` 명령을 다시 실행한다. 원래 버전은 두 번째 인자가 필요하지만 수정 버전은 정수 상수를 사용한다. AArch64에서 `add w0, w0, #1`처럼 즉시값이 보일 수 있다. `-O0`를 써서 다시 생성하면 저장·복원 명령이 추가될 수 있으니 비교할 때는 레이블과 실제 명령을 구분한다.

### 참고 자료

- [Arm AAPCS64 §6.1.1, §6.8, §6.9](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [Arm A64 Instruction Set Architecture Guide — 범용 레지스터](https://documentation-service.arm.com/static/68cd1a81cccf2a5517018d62#page=12)
- [C17 투표 초안 N2176 §6.2.5, §6.5 ¶5](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
