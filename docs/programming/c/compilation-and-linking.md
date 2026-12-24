# 17. 컴파일과 링킹

## 학습 목표

- 헤더의 선언을 공유하는 두 C 소스에서 각각 목적 파일을 만든다.
- 호출부의 컴파일 성공과 실행 파일의 링크 성공을 구분한다.
- 구현 목적 파일을 빠뜨렸을 때의 진단을 확인하고 올바른 파일을 추가해 복구한다.

## 핵심 개념

C 소스가 `#include`로 가져온 내용을 포함해 전처리되면 하나의 번역 단위가 된다. `cc -c`는 번역 단위 하나를 목적 파일로 만든다. 헤더에 있는 `adjust` 선언 덕분에 호출부는 인자와 반환 타입을 확인할 수 있다. 링크할 때는 구현 쪽의 목적 파일에 있는 외부 정의가 호출부의 참조를 해결한다.

호출부와 구현부 모두 같은 헤더를 포함한다. 그래야 구현의 함수 타입을 바꿨을 때 그 정의가 헤더 선언과 호환되는지 컴파일러가 확인할 수 있다. 이 실습에서 구현 파일은 헤더의 선언에 맞는 정의 한 개를 제공한다.

## 실행 예제

`adjust(7u)`가 계산하는 값을 예측한다. 소스와 헤더의 위치는 다음과 같다.

```c
--8<-- "examples/c/17.c"
```

```c
--8<-- "examples/c/linking/adjust.h"
```

```c
--8<-- "examples/c/linking/adjust.c"
```

저장소 루트에서 두 목적 파일을 따로 만들고 링크한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic -DLESSON17_SPLIT \
  -c examples/c/17.c -o "$lab_dir/main.o"
cc -std=c17 -Wall -Wextra -Werror -pedantic \
  -c examples/c/linking/adjust.c -o "$lab_dir/adjust.o"
cc "$lab_dir/main.o" "$lab_dir/adjust.o" -o "$lab_dir/linked"
"$lab_dir/linked"
```

```text
--8<-- "examples/c/expected/17.txt"
```

`-DLESSON17_SPLIT`를 지정하면 호출부에서 `adjust.c`를 포함하지 않는다. 이 옵션을 생략하는 단일 소스 모드는 번호가 붙은 예제 하나씩 빌드하는 저장소 러너와 같은 코드를 사용하기 위한 구성이다. 아래 실습에서는 분리 모드에서 만든 `main.o`와 `adjust.o`를 쓴다.

## 시스템 및 CPU 관점

목적 파일은 해당 번역 단위의 코드와 외부 참조를 기록할 수 있다. 링크는 목적 파일의 참조와 정의를 연결하고, 필요하면 주소가 정해진 뒤 기계 코드를 조정한다. 여기서 사용하는 `cc` 명령의 옵션과 목적 파일 형식은 사용하는 도구의 규약이다.

## 실습 및 해설

**구현 목적 파일을 빠뜨린다.** 위에서 `main.o`를 만드는 단계는 이미 성공했다. 이제 이 파일만 링크하면 어떤 이름이 진단에 들어갈지 예측한다. 아래 명령은 Linux GCC 환경에서 실패 상태와 `adjust`를 가리키는 진단을 확인한 뒤 구현 목적 파일을 추가해 복구한다.

```bash
if LC_ALL=C cc "$lab_dir/main.o" -o "$lab_dir/incomplete" 2>"$lab_dir/link-error.txt"; then
  printf '%s\n' 'expected the link to fail' >&2
  exit 1
fi
grep -E 'undefined reference.*adjust' "$lab_dir/link-error.txt"
cc "$lab_dir/main.o" "$lab_dir/adjust.o" -o "$lab_dir/recovered"
"$lab_dir/recovered"
```

헤더 덕분에 컴파일은 성공하지만, 첫 링크에는 `adjust`의 정의가 없다. 링크 오류의 세부 문구나 주소는 도구에 따라 달라진다. 구현 객체를 추가한 뒤에는 기대출력 한 줄이 나온다.

## 참고 자료

- [C17 투표 초안 N2176 §5.1.1.1–§5.1.1.2, §6.2.2, §6.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 컴파일과 링킹

### 동작 모델

1. 각 소스에 포함된 헤더에서 `adjust`의 함수 선언을 읽는다.
2. `main.o`에는 `adjust` 호출이, `adjust.o`에는 그 함수의 정의가 들어간다.
3. 링크가 두 파일을 결합한다. 이후 실행 파일을 시작할 수 있다.

### 독립 컴파일러 실험

분리 빌드와 단일 소스 빌드가 같은 결과를 내는지 비교한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/17.c -o "$lab_dir/one-unit"
"$lab_dir/one-unit" > "$lab_dir/one-unit.txt"
"$lab_dir/linked" > "$lab_dir/linked.txt"
diff -u examples/c/expected/17.txt "$lab_dir/linked.txt"
diff -u "$lab_dir/one-unit.txt" "$lab_dir/linked.txt"
```

### CPU 실행 및 성능 분석

번역 단위를 따로 컴파일할 때 호출부 컴파일러는 구현 본문을 볼 수 없다. 링크 타임 최적화를 사용하면 여러 파일의 코드를 함께 분석할 수 있다. 실험에서 비교하는 것은 최적화 시간이나 명령 수보다 프로그램의 결과다.

### 난이도별 실습 및 해설

**구현만 새로 컴파일한다.** 같은 디렉터리의 `main.o`는 유지한다. `sed`로 구현 사본에서 더하는 값을 `5u`로 바꾼 뒤 새 목적 파일만 만들어 링크한다. 실행 전에 원래 프로그램과 새 프로그램의 출력을 비교해 보자.

```bash
sed 's/value + 3u/value + 5u/' examples/c/linking/adjust.c > "$lab_dir/adjust-five.c"
cc -std=c17 -Wall -Wextra -Werror -pedantic -Iexamples/c/linking \
  -c "$lab_dir/adjust-five.c" -o "$lab_dir/adjust-five.o"
cc "$lab_dir/main.o" "$lab_dir/adjust-five.o" -o "$lab_dir/five"
"$lab_dir/five"
```

예상 출력은 `input=7 adjusted=12`다. 이름과 함수 타입을 그대로 유지했기 때문에 호출부를 다시 컴파일하지 않고 새 정의와 링크할 수 있다.

**선택 실습. 목적 파일의 심벌을 읽는다.** Linux의 ELF 목적 파일과 GNU Binutils가 있다면, 위에서 만든 두 파일에서 `adjust`의 참조와 정의를 찾는다.

```bash
nm -A "$lab_dir/main.o" "$lab_dir/adjust.o" | grep -E '[[:space:]]adjust$'
readelf -Ws "$lab_dir/main.o" | grep -E '[[:space:]]adjust$'
readelf -Ws "$lab_dir/adjust.o" | grep -E '[[:space:]]adjust$'
```

`nm`에서 `main.o`의 `U`는 미정의 참조, `adjust.o`의 `T`는 코드 섹션의 외부 정의를 뜻한다. `readelf`의 섹션 인덱스(`Ndx`)는 호출부에서 `UND`, 구현부에서 섹션 번호로 나타난다. 심벌 값과 섹션 번호는 빌드 환경에 따라 달라질 수 있다.

### 참고 자료

- [C17 투표 초안 N2176 §6.7.6.3, §6.9.1, §6.10.2](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [GNU Binutils nm 매뉴얼](https://sourceware.org/binutils/docs/binutils/nm.html)
- [GNU Binutils readelf 매뉴얼](https://sourceware.org/binutils/docs/binutils/readelf.html)
