# 08. 문자열

## 학습 목표

- 문자 배열의 용량과 첫 널 문자 앞까지의 문자열 길이를 구분한다.
- 빈 문자열과 널 문자가 없는 배열에서 안전하게 검사할 범위를 정한다.
- 문자열을 복사할 때 종료 문자까지 들어갈 공간이 있는지 확인한다.

## 핵심 개념

[07강 포인터](pointers.md)에서 포인터를 역참조하기 전에 접근 가능한 대상을 확인했다. 문자 배열의 주소에도 용량 정보가 들어 있지 않다. C 문자열은 첫 널 문자 `'\0'`를 포함해 끝난다. `'\0'`은 숫자 모양의 문자 `'0'`과 다르다.

`const char word[] = "CPU";`는 `C`, `P`, `U`와 종료 널을 저장하므로 배열 용량은 `4`바이트다. `strlen(word)`는 널 앞의 `3`바이트를 센다. `strlen`과 `%s`를 쓰기 전에 유효한 종료 문자가 있다는 것을 보장해야 한다. 다중 바이트로 표현되는 문자에서 `strlen`의 바이트 수와 사람이 읽는 글자 수는 달라질 수 있다.

C에서는 `char a[3] = "CPU";`도 유효한 배열 초기화다. 배열이 세 글자를 담으면 빈 칸이 없어 종료 널은 저장되지 않는다. 이 배열은 세 바이트짜리 문자 배열로 다루고, `strlen(a)`나 널 종료를 요구하는 `printf("%s", a)`에 넘기지 않는다. C 문자열이 필요하면 `char a[4] = "CPU";`처럼 널 자리까지 확보하거나 `char a[] = "CPU";`로 크기를 추론하게 한다.

## 실행 예제

네 배열을 각각 살펴보고 첫 널 문자가 어디에 있을지 예측한다. `embedded`의 `B`가 출력되는지, `raw`와 `empty`가 어떻게 다른지도 기록한다.

```c
--8<-- "examples/c/08.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/08.c -o "$lab_dir/strings"
"$lab_dir/strings"
```

예상 출력

```text
--8<-- "examples/c/expected/08.txt"
```

`inspect`에 주소와 읽을 수 있는 바이트 수를 함께 전달한다. `i < capacity`가 참인 동안에만 `bytes[i]`를 읽는다. `embedded`는 첫 널에서 길이 `1`로 끝난다. `raw`는 범위 안에 널이 없어 문자열 출력으로 넘어가지 않는다. `empty`는 첫 바이트가 널이므로 길이가 `0`인 문자열이다.

## 시스템 및 CPU 관점

문자열 길이를 구할 때는 첫 널의 위치를 찾아야 한다. 라이브러리는 이 탐색을 여러 방식으로 구현할 수 있다. 프로그램에서 확인할 것은 배열의 접근 가능한 범위와 첫 널까지의 길이다.

## 실습 및 해설

1. **종료 문자를 추가한다.** `cp examples/c/08.c "$lab_dir/strings-lab.c"`로 복사한다. 사본의 `raw` 초기화 목록 뒤에 `'\0'`을 추가한다. 위 빌드 명령의 소스를 사본으로 바꾸어 실행한다. `raw: capacity=4 length=3 text="ABC"`가 나온다. 널은 배열 한 칸을 쓰지만 길이에는 포함되지 않는다.
2. **검사 범위를 줄인다.** 같은 사본에서 `inspect("word", word, sizeof word);`의 마지막 인자를 `sizeof word - 1`로 바꾼다. 다시 빌드하고 실행한다. 원래 배열은 그대로지만 검사 범위가 널 직전에서 끝나므로 `word: capacity=3 no terminator`가 나온다.
3. **리터럴로 널 없는 배열을 만든다.** 원본의 새 사본에서 `raw` 선언을 `char raw[3] = "CPU";`로 바꿔 빌드·실행한다. GCC 15에서 `-Wunterminated-string-initialization` 진단이 오류로 나오면 세 바이트 실습 빌드에만 `-Wno-error=unterminated-string-initialization`을 추가해 경고로 확인한다. `raw: capacity=3 no terminator`가 나온다. 크기를 `4`로 고쳐 다시 실행하면 `raw: capacity=4 length=3 text="CPU"`가 나온다.

## 참고 자료

- [C17 투표 초안 N2176 §6.4.5, §6.5.13, §6.7.9, §7.1.1, §7.21.6.1, §7.24.6.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

- [GCC 15.2 진단 옵션](https://gcc.gnu.org/onlinedocs/gcc-15.2.0/gcc/Warning-Options.html#index-Wunterminated-string-initialization)

## 심화 교재: 문자열과 메모리 탐색

### 동작 모델

1. 현재 인덱스가 읽을 수 있는 범위 안인지 검사한다.
2. 범위 안이면 해당 바이트를 읽고, 널이면 문자열의 끝으로 처리한다.
3. 널보다 범위 끝이 먼저 오면 문자열 처리를 거절한다.

### 독립 컴파일러 실험

Linux GCC에서 끝까지 읽어도 널이 없는 배열과 첫 바이트가 널인 배열을 새니타이저와 함께 확인한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/08.c -o "$lab_dir/strings-sanitized"
"$lab_dir/strings-sanitized" > "$lab_dir/strings.txt"
diff -u examples/c/expected/08.txt "$lab_dir/strings.txt"
```

### CPU 실행 및 성능 분석

검사 범위가 `0`이면 첫 바이트도 읽지 않는다. `while`의 조건에서 범위를 확인하는 식을 먼저 두어야 이 동작을 보장할 수 있다. 예제에서 `strlen`은 검사가 끝난 뒤에만 호출된다.

### 난이도별 실습 및 해설

**복사할 공간을 확인한다.** 다음 코드를 `"$lab_dir/string-copy.c"`에 저장한다. 같은 원본을 크기 3과 4의 배열에 복사할 때 결과를 미리 적는다.

```c
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

static bool copy_text(char target[], size_t capacity, const char source[]) {
    size_t length = strlen(source);
    if (length >= capacity) {
        return false;
    }
    memcpy(target, source, length + 1);
    return true;
}

int main(void) {
    char short_buffer[3] = "ok";
    char exact[4] = "";
    bool short_ok = copy_text(short_buffer, sizeof short_buffer, "CPU");
    bool exact_ok = copy_text(exact, sizeof exact, "CPU");

    printf("short: %s, text=%s\n", short_ok ? "ok" : "rejected", short_buffer);
    printf("exact: %s, text=%s\n", exact_ok ? "ok" : "rejected", exact);
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/string-copy.c" -o "$lab_dir/string-copy"
"$lab_dir/string-copy"
```

```text
short: rejected, text=ok
exact: ok, text=CPU
```

호출자는 유효한 원본 문자열과 겹치지 않는 대상 범위를 제공한다. 길이 `3`인 문자열은 널까지 `4`바이트가 필요하다. 짧은 배열은 쓰기 전에 거절되어 원래 값 `ok`가 유지된다.

### 참고 자료

- [C17 투표 초안 N2176 §7.24.2.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [09강 구조체](structs.md)에서 문자열 주소와 다른 정보를 하나의 레코드로 묶는다.
