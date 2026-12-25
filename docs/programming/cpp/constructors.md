# 10. 생성자

## 학습 목표

- 생성자에 입력을 전달하고 멤버 초기화 리스트에서 멤버의 초기값을 정한다.
- 멤버 선언 순서가 초기화 순서를 결정하고 생성자 본체는 그 뒤에 실행됨을 설명한다.
- `explicit` 생성자의 직접 초기화와 암시적 변환을 구분한다.

## 핵심 개념

[09강 클래스](classes.md)의 카운터는 멤버 선언에서 시작값을 지정했다. 객체마다 시작값이 다르면 생성자 인자를 사용한다. 생성자는 클래스와 같은 이름을 쓰고 반환 타입을 적지 않는다. `: base_{…}, total_{…}`는 **멤버 초기화 리스트(초기화 목록)**다. 콜론 뒤에 멤버별 초기값을 적으며, 생성자 본체에 들어가기 전에 이 값으로 멤버를 초기화한다.

`Reading`의 `base_`는 `const` 멤버라 초기화가 끝난 다음 다시 대입할 수 없다. `total_`이 `base_`를 사용하므로 `base_`를 먼저 선언한다. 비정적 멤버의 초기화 순서는 **클래스 안의 선언 순서**이며, 본체는 그 뒤에 실행된다.

`total_`을 먼저 선언하면 리스트에 `base_`를 먼저 적어도 `total_`을 초기화하는 `base_ + 1u`가 아직 초기화되지 않은 `base_`의 값을 읽는다. 예제의 지역 객체에서 이 읽기는 C++20의 **정의되지 않은 동작(UB)**이다. 선언 순서를 뒤집은 코드는 실행하지 않는다.

## 실행 예제

`const Reading reading{3u};`에서 초기화 로그 두 줄과 생성자 본체 로그가 어떤 순서로 나오는지 적는다.

```cpp
--8<-- "examples/cpp/10.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -Wreorder examples/cpp/10.cpp -o "$lab_dir/constructors"
"$lab_dir/constructors"
```

```text
--8<-- "examples/cpp/expected/10.txt"
```

`base_`가 먼저 `3`으로 초기화되므로 `total_`의 초기값을 계산할 때 읽을 수 있다. 두 초기화를 마친 후 `constructor body`가 나온다. `explicit`이어도 `Reading reading{3u};`처럼 직접 리스트 초기화에는 사용할 수 있다.

## 시스템 및 CPU 관점

초기화와 이후 대입은 언어에서 구분된다. 별도 호출 명령이나 스택 저장이 생성되는지는 최적화에 따라 달라진다. 이 예제의 출력은 관찰 가능하므로 순서가 유지된다.

## 실습 및 해설

각 실습에서 원본을 `cp examples/cpp/10.cpp "$lab_dir/constructors-lab.cpp"`로 복사한다. 실행 예제 명령의 소스 경로를 사본으로 바꾸어 검증한다. 실패를 관찰하는 실험은 구문 검사로만 실행한다.

## 참고 자료

- [N4861 [class.ctor] — 생성자](https://timsong-cpp.github.io/cppwp/n4861/class.ctor) · [N4861 [class.base.init] — 멤버 초기화 순서](https://timsong-cpp.github.io/cppwp/n4861/class.base.init) · [N4861 [basic.life] — 객체 수명](https://timsong-cpp.github.io/cppwp/n4861/basic.life)

## 심화 교재: 생성자와 초기화 순서

```mermaid
flowchart LR
    A["생성 인자"] --> B["base_ 초기화"]
    B --> C["total_ 초기화"]
    C --> D["생성자 본체"]
```

이 클래스에는 기반 클래스가 없다. 기반 클래스가 있는 경우의 초기화는 [16강 상속](inheritance.md)과 표준의 초기화 규칙으로 이어진다. 생성 도중 실패했을 때 이미 완성된 멤버를 정리하는 내용은 [11강 소멸자](destructors.md)에서 다룬다.

### 독립 컴파일러 실험

#### 실험 1

최적화 수준을 바꿔 초기화 로그와 본체 로그가 같은 순서인지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic -Wreorder "-$opt" \
    examples/cpp/10.cpp -o "$lab_dir/constructors-$opt"
  "$lab_dir/constructors-$opt" > "$lab_dir/constructors-$opt.txt"
done
diff -u "$lab_dir/constructors-O0.txt" "$lab_dir/constructors-O2.txt"
```

#### 실험 2

멤버 선언을 유지하면서 멤버 초기화 리스트의 표기만 바꾼 별도 파일을 만든다. `-Wreorder` 진단은 순서가 뒤집힌 목록을 찾는 보조 도구다.

```bash
sed 's/: base_{record("base", input)}, total_{record("total", base_ + 1u)}/: total_{record("total", base_ + 1u)}, base_{record("base", input)}/' \
  examples/cpp/10.cpp > "$lab_dir/reordered.cpp"
LC_ALL=C c++ -std=c++20 -Wall -Wextra -Werror -pedantic -Wreorder \
  -fsyntax-only "$lab_dir/reordered.cpp"
```

목록을 뒤집어도 언어가 정한 순서는 `base_`, `total_`다. 리스트를 선언 순서에 맞추면 이 진단이 사라진다. 이 실험에서는 선언을 바꾸지 않으므로 `total_`의 초기값은 초기화가 끝난 `base_`를 사용한다.

### 난이도별 실습 및 해설

??? question "초급. 입력을 0으로 바꾸기"
    사본에서 `reading{3u}`를 `reading{0u}`로 바꾸고 실행한다.

    ??? success "해설"
        `init base: 0`, `init total: 1`이 본체 로그보다 먼저 나온다. 값만 달라지고 초기화 순서는 유지된다.

??? question "중급. 본체에서 total을 한 번 더 바꾸기"
    원본 사본에서 본체 로그 직후에 `++total_;`을 추가한다. `init total`과 최종 `reading`을 비교한다.

    ??? success "해설"
        초기화 로그는 계속 `init total: 4`다. 본체에 들어갈 때 이미 초기화가 끝났고, 추가 증가가 최종 `reading: 3, 5`에 반영된다.

??? question "고급. 복사 초기화의 실패 재현하기"
    원본 사본에서 `const Reading reading{3u};`를 `const Reading reading = 3u;`로 바꾼다. 실험 2의 구문 검사 명령을 사본에 적용한 뒤 원래 선언으로 복구한다.

    ??? success "해설"
        이 복사 초기화에는 `explicit` 생성자를 통해 `unsigned`를 `Reading`으로 암시 변환할 수 없다. `reading{3u}`로 되돌리면 직접 리스트 초기화가 된다.

### 어셈블리 재현 방법

초기화 로그가 없는 아래 함수를 `"$lab_dir/value.cpp"`에 저장한다. 간단한 생성과 멤버 읽기가 최적화에서 어떤 명령으로 남는지 확인한다.

```cpp
struct Value {
    int number;
    explicit Value(int input) : number{input} {}
};

int read_value(int input) {
    return Value{input}.number;
}
```

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" -S \
    "$lab_dir/value.cpp" -o "$lab_dir/value-$opt.s"
done
```

호스트에서 인자와 반환이 같은 레지스터를 쓰는 경우 반환 명령만 남을 수도 있다. 출력이 있는 대표 예제에는 같은 관찰 결과를 적용할 수 없다.

- [N4861 [dcl.init] — 초기화 방식](https://timsong-cpp.github.io/cppwp/n4861/dcl.init) · [N4861 [dcl.fct.spec] — explicit](https://timsong-cpp.github.io/cppwp/n4861/dcl.fct.spec)

## 확인 퀴즈

??? question "Q1. base_와 total_ 중 어떤 멤버가 먼저 초기화되는가?"
    ??? success "정답과 해설"
        클래스에서 `base_`를 먼저 선언했으므로 먼저 초기화된다. 멤버 초기화 리스트의 표기로 순서를 바꿀 수 없다.

??? question "Q2. 생성자 본체가 시작될 때 total_이 이미 초기화됐는가?"
    ??? success "정답과 해설"
        초기화가 끝난 뒤에 본체가 실행된다. 본체에서 값을 바꾸는 것은 그 이후의 연산이다.

??? question "Q3. 왜 base_를 본체에 들어가서 대입하지 않는가?"
    ??? success "정답과 해설"
        `base_`는 `const` 데이터 멤버다. 초기값을 설정해야 하며 이후에는 대입할 수 없다.

??? question "Q4. explicit이어도 Reading reading{3u}가 가능한가?"
    ??? success "정답과 해설"
        가능하다. 직접 리스트 초기화에서 해당 생성자를 사용할 수 있다.
