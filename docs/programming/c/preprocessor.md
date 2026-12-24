# 14. 전처리기

## 학습 목표

- 함수형 매크로의 인자와 전체 식에 각각 괄호가 필요한 이유를 전개 결과로 설명한다.
- 괄호가 있는 매크로와 `static inline` 함수에서 같은 인자 식이 몇 번 평가되는지 확인한다.
- `cc -E`로 컴파일러에 전달되는 식을 보고 실행 결과를 예측한다.
- 빌드 옵션과 `#if`로 번역에 포함할 코드를 선택한다.

## 핵심 개념

함수형 매크로를 호출하는 모양의 전처리 토큰을 만나면 인자 토큰이 치환 목록에 들어간다. `RAW_DOUBLE(1u + 2u)`는 `1u + 2u + 1u + 2u`가 된다. 각 인자에 괄호를 붙이면 인자가 하나의 식으로 묶이고, 전체에 괄호를 붙이면 주변 연산자가 매크로의 일부만 먼저 계산하는 일을 피할 수 있다.

`DOUBLE(x)`의 치환 목록에는 `(x)`가 두 번 있다. 전처리 후 두 위치에 들어간 식이 각각 평가될 수 있다. 이 예제에서 `doubled(sample())`은 함수 호출의 인자 식 `sample()`을 한 번 평가하고, `doubled`의 본문에서는 받은 값인 `value`를 사용한다.

## 실행 예제

`2u * RAW_DOUBLE(1u + 2u)`에서 무엇이 먼저 곱해지는지 적어 보자. 이어서 `DOUBLE(sample())`과 `doubled(sample())`의 반환값과 호출 횟수를 각각 예측한다.

```c
--8<-- "examples/c/14.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/14.c -o "$lab_dir/macros"
"$lab_dir/macros"
```

예상 출력

```text
--8<-- "examples/c/expected/14.txt"
```

첫 식에서는 곱셈이 앞의 `2u * 1u`에만 적용되어 `7`이다. 두 번째 식에서는 괄호로 묶인 두 `3`을 더한 값 전체에 곱해 `12`다. `sample`의 두 호출은 어느 쪽이 먼저 실행되든 함수 본문끼리 섞이지 않는다. 각 호출은 카운터를 한 번 증가시키고 같은 `3u`를 반환하므로, 합계와 최종 호출 횟수는 고정된다. 카운터의 출력은 호출을 마친 다음 문장에서 한다.

## 시스템 및 CPU 관점

전처리기가 매크로를 전개한 뒤 컴파일러가 그 식을 해석한다. N2176 §6.7.4 문단 6에서 `inline`은 함수 호출을 가능한 한 빠르게 처리하라는 제안이며, 제안이 얼마나 효과를 내는지는 구현 정의다. 각주 140은 호출 위치에 함수 본문을 펼치는 인라인 대체를 가능한 방법의 하나로 든다. 각주 141은 인라인 대체를 전혀 하지 않는 구현도 예로 든다. 본문을 펼친 빌드에서도 `doubled(sample())`의 인자 평가와 함수 본문의 이름 해석은 함수 호출의 규칙을 따른다. [N2176 §6.7.4 문단 6 및 각주 140–141](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf#page=109)

## 실습 및 해설

1. **괄호를 한 단계씩 붙인다.** `cp examples/c/14.c "$lab_dir/macros-lab.c"`로 복사한다. 사본에서 `RAW_DOUBLE(x)`의 치환 목록을 `(x) + (x)`로 바꾼다. 위 명령의 소스 경로를 사본으로 바꿔 빌드·실행한다. 첫 줄은 `raw: 9`다. 두 `3`이 분리되어 있고 첫 번째 `3`에만 `2`가 곱해진다.
2. **전체 식을 묶는다.** 같은 치환 목록을 `((x) + (x))`로 바꾼 뒤 다시 실행한다. 첫 줄은 `raw: 12`가 된다. `macro` 줄의 호출 횟수는 `2`로 유지된다. 괄호는 식을 묶고, 치환 위치의 수는 그대로다.

### 조건부 컴파일로 추적 메시지 고르기

아래 코드를 `"$lab_dir/trace.c"`에 저장한다. 두 번째 빌드에서는 `-DTRACE=1`로 전처리 매크로 값을 지정한다.

```c
#include <stdio.h>

#ifndef TRACE
#define TRACE 0
#endif

int main(void) {
#if TRACE
    puts("trace on");
#else
    puts("trace off");
#endif
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/trace.c" -o "$lab_dir/trace-off"
cc -std=c17 -Wall -Wextra -Werror -pedantic -DTRACE=1 "$lab_dir/trace.c" -o "$lab_dir/trace-on"
"$lab_dir/trace-off"
"$lab_dir/trace-on"
```

첫 실행은 `trace off`, 두 번째는 `trace on`을 출력한다. 두 번째 빌드에서는 `TRACE`가 이미 정의되어 기본값 선언을 건너뛴다. 두 빌드 명령에 `-E -P`를 사용하고 `-o`와 그 대상 경로를 빼면 각각 선택된 `puts` 문장 하나를 전처리 결과에서 확인할 수 있다. `#if`는 번역 전에 포함할 토큰을 고른다. [N2176 §6.10.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 참고 자료

- [C17 투표 초안 N2176 §5.1.1.2, §6.5 문단 2, §6.5.2.2, §6.7.4, §6.10.3–§6.10.3.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 전처리기와 번역 단계

예를 들어 소스에서 `DOUBLE(i++)`를 사용하면 치환 뒤 덧셈의 양쪽에 `i++`가 놓인다. 두 피연산자의 수정이 순서 지어지지 않아 같은 객체를 두 번 수정하는 이 식은 정의되지 않은 동작이다. 여기서는 소스에 넣거나 실행하지 않는다. 앞의 예제는 호출 본문 사이에 적용되는 C17의 순서 규칙을 이용해 호출 횟수 차이만 재현한다.

### 동작 모델

1. 전처리기가 함수형 매크로의 인자 토큰을 치환하고 결과를 다시 스캔한다.
2. 컴파일러가 괄호와 연산자 우선순위에 따라 확장된 식을 해석한다.
3. 실행 시 그 식에 실제로 남은 호출이 평가된다. 일반 함수 호출은 전처리 결과에도 함수 이름과 호출식이 남는다.

### 독립 컴파일러 실험

원본의 전처리 결과에서 네 줄만 읽는다. `-P`는 줄 번호 지시문을 생략한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -E -P examples/c/14.c > "$lab_dir/macros.i"
grep -E 'printf\("(raw|grouped):|unsigned (macro_result|function_result) =' "$lab_dir/macros.i"
```

```text
    printf("raw: %u\n", 2u * 1u + 2u + 1u + 2u);
    printf("grouped: %u\n", 2u * ((1u + 2u) + (1u + 2u)));
    unsigned macro_result = ((sample()) + (sample()));
    unsigned function_result = doubled(sample());
```

위 표기는 GCC 출력의 예다. GCC는 토큰 사이 공백을 줄이거나 토큰이 붙는 것을 막기 위해 공백을 넣을 수 있다. 전처리 결과를 확인할 때는 들여쓰기나 공백의 개수 대신 토큰의 순서와 괄호를 비교한다. 문자열 리터럴 안의 공백은 문자열 값의 일부다. [GCC 전처리 출력](https://gcc.gnu.org/onlinedocs/cpp/Preprocessor-Output.html)

### CPU 실행 및 성능 분석

매크로가 치환한 식에 계산이나 함수 호출이 여러 번 남으면 그 비용도 생길 수 있다. 최적화된 `static inline` 함수는 실제 호출 명령을 없앨 수 있다. 성능을 판단하기 전에 전처리 결과에서 인자 식이 반복되는지 확인한다.

### 난이도별 실습 및 해설

**계산 결과를 저장하고 그 값을 매크로에 넘긴다.** 사본을 원본으로 되돌리고 `unsigned macro_result = DOUBLE(sample());`을 아래 두 줄로 바꾼다. 매크로와 함수의 출력에서 각각 호출 횟수를 예측한 뒤 다시 실행한다.

```c
    unsigned value = sample();
    unsigned macro_result = DOUBLE(value);
```

두 줄 모두 `result=6 calls=1`이 된다. 매크로는 여전히 `value`를 두 번 사용하지만 `sample` 호출은 이미 이전 문장에서 한 번 끝났다. 일반 함수로 쓸 수 있는 계산이면 `doubled`처럼 타입을 지정하고 호출부에서 평가 횟수를 분명히 할 수 있다.

### 참고 자료

- [C17 투표 초안 N2176 §6.5.2.2 문단 10, §6.7.4, §6.10.3.1–§6.10.3.4](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
