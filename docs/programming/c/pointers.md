# 07. 포인터

## 학습 목표

- `const int *`와 `int *const`에서 각각 주소와 값 중 무엇을 바꿀 수 있는지 구분한다.
- `int **`로 호출자의 포인터에 새 주소를 저장하고, 같은 `int`를 `const void *`로 전달한다.
- 배열 끝 바로 다음 주소의 사용 범위와 널 값의 처리 결과를 예측한다.

## 핵심 개념

[입문 05. 포인터 첫걸음](../c-basics/pointers-basics.md)의 `&`, `*`, `NULL`과 [06강 배열](arrays.md)의 길이와 인덱스 검사를 사용한다. 배열을 기준으로 계산한 포인터는 같은 배열 내부 또는 끝 바로 다음(one-past) 위치에 있어야 한다. 끝 바로 다음 위치는 원소를 가리키지 않는다.

| 선언 | 바꿀 수 있는 것 |
|---|---|
| `const int *view` | `view`에 다른 주소를 저장할 수 있다. `*view`를 통해서는 값을 쓸 수 없다. |
| `int *const fixed` | `*fixed`를 통해 가리키는 `int` 값을 바꿀 수 있다. `fixed`에 저장된 주소는 초기화한 뒤 고정된다. |
| `const int *const fixed_view` | 초기화한 주소가 고정되고, `*fixed_view`를 통해서는 값을 쓸 수 없다. |

`int **`는 `int *` 객체의 주소를 받는다. `&selected`를 넘기면 `out`은 `selected`의 주소를, `*out`은 호출자의 포인터 변수 `selected` 자체를 나타낸다. `out`이 유효하면 `*out`의 기존 값이 `NULL`이어도 `*out = score`로 새 주소를 저장할 수 있다.

객체 포인터는 `void *`에 담았다가 원래 객체 타입의 포인터로 되돌릴 수 있다. `void *`에서 바로 값을 읽거나 포인터 산술을 하는 것은 ISO C17에서 허용되지 않는다. `void *`에는 대상 타입을 알려 주는 정보가 없으므로, 넘기는 쪽과 받는 쪽이 실제 객체 타입과 수명을 약속해야 한다. `const` 객체 주소를 받을 때는 `const void *`를 쓴다. `void **`는 `int **` 대신 쓸 수 없다. 두 선언은 서로 다른 타입의 포인터 객체를 가리킨다.

## 실행 예제

`*fixed`에 새 값을 쓴 뒤 `view`가 읽는 값과, `select_score` 뒤에 `print_score`가 읽는 값을 예측한다.

```c
--8<-- "examples/c/07.c"
```

저장소 루트에서 실행:

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/07.c -o "$lab_dir/pointers"
"$lab_dir/pointers"
```

```text
--8<-- "examples/c/expected/07.txt"
```

## 시스템 및 CPU 관점

`view + 1`은 다음 `int`의 주소를 지정한다. 컴파일러는 대상 타입의 크기에 맞춰 주소를 계산한다. 예제 출력에는 메모리 주소를 넣지 않는다.

## 실습 및 해설

**문제 1.** `view`가 `scores[0]`을 가리킬 때 `view + 2`를 만들 수 있는가? 그 주소를 역참조할 수 있는가?

**해설:** `view + 2`는 두 원소 배열의 끝 바로 뒤(one-past)를 가리킨다. 그 주소를 만들 수 있지만 역참조는 정의되지 않은 동작이다. 실습에서는 역참조를 실행하지 않는다.

**문제 2.** 값을 바꾸는 문장과 가리키는 곳을 바꾸는 문장을 하나씩 적용해 어떤 출력이 바뀌는지 찾는다.

1. `cp examples/c/07.c "$lab_dir/pointers-lab.c"`로 사본을 만들고 `*fixed = 6;`만 `*fixed = 8;`로 바꾼다. 위 명령의 소스를 사본으로 바꾸어 빌드·실행한다. `first`만 `8`이 된다. `fixed`와 초기 `view`가 첫 원소를 함께 가리킨다.
2. 같은 사본에서 첫 번째 `select_score` 호출의 두 번째 인자를 `&scores[0]`으로 바꾸고 다시 실행한다. `selected`와 `context`도 `8`이 된다. 둘째 원소 값과 마지막 널 설정은 그대로라 `second: 5`와 `cleared: yes`가 유지된다.

**문제 3.** `int *selected`에서 `&selected`를 넘기는 이유와 `print_score(NULL)`이 안전한 이유를 설명한다.

**해설:** `selected`만 넘기면 주소 값의 복사본이 전달된다. `&selected`를 넘기면 `select_score`가 호출자의 포인터 객체에 새 주소를 저장할 수 있다. `print_score`는 `context`가 `NULL`이면 역참조를 건너뛴다. `NULL`이 아닌 값에는 실제로 살아 있는 `int` 객체의 주소를 넘겨야 한다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [C17 투표 초안 N2176 §6.2.4, §6.3.2.3, §6.5.3.2, §6.5.6, §6.7.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 포인터와 주소 의존성

포인터 산술은 동일 배열과 one-past 범위에서만 정의된다. one-past는 역참조할 수 없다. 유효성에는 수명, 정렬, 타입 접근 규칙도 포함된다.

### 동작 모델

```mermaid
flowchart LR
    N0["포인터"]
    N1["대상 주소"]
    N2["대상 값"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
int read_value(const int *p) {
    return *p;
}
```

위 코드를 `lab.c`로 저장하고 현재 환경의 C 컴파일러로 실행한다.

```bash
cc -std=c17 -O0 -S lab.c -o O0.s
cc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표적인 AArch64 명령 조각 (설명용이며 실제 컴파일 출력은 아님; 레이블과 레지스터 배치는 예시):

```asm
ldr w0,[x0]
ret
```

### CPU 실행 및 성능 분석

연결 리스트에서는 다음 주소가 이전 load 결과에 의존하여 메모리 수준 병렬성이 제한될 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** NULL이 아니면 항상 유효한가?

해설: 아니다. dangling 또는 잘못된 주소일 수 있다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 반환값을 얻으려면 `p`가 가리키는 `int`를 읽는다. 스택에 포인터 인자를 임시 저장하는지는 최적화와 대상 아키텍처에 따라 달라진다. 실제 출력에서 메모리 접근, 분기, 호출을 찾아 분류한다.

**고급 — 응용:** 실행 예제에서 `print_score(context)`의 인자를 `&scores[0]`으로 바꾼다. `context` 변수 선언은 지운다. 두 `int` 객체는 계속 살아 있다. `selected`와 `context` 출력이 어떻게 달라지는지 확인한다.

해설: `selected`는 둘째 원소를 계속 가리켜 `5`를 출력한다. `print_score`는 첫째 원소 주소를 받아 `context: 6`을 출력한다. `int *`가 매개변수 `const void *`로 변환되고, 함수 안에서 `const int *`로 되돌아온다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
- [08강 문자열](strings.md)에서 문자 배열의 주소로 접근 가능한 범위와 종료 문자를 확인한다.
