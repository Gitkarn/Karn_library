# 08. 객체 수명

## 학습 목표

- 이름의 범위, 저장 공간, 객체의 수명을 구분한다.
- 중첩 블록과 문장 끝에서 파괴가 일어나는 순서를 출력으로 추적한다.
- 호출이 끝난 뒤 문자열이 필요할 때 값을 반환하는 이유를 설명한다.

## 핵심 개념

[07강 스코프](scope.md)의 이름 가림은 대상 객체를 없애지 않는다. 수명은 객체를 사용할 수 있는 기간이다. 예제와 같은 클래스 객체는 일반적으로 적절한 저장 공간에서 초기화를 마치면 수명이 시작되고 소멸자 호출이 시작되면 끝난다. 객체의 수명이 끝난 뒤에도 그 객체가 차지하던 저장 공간은 남아 있을 수 있으며, 나중에 다른 객체를 만드는 데 재사용될 수도 있다. 생성·파괴 중에는 별도의 접근 규칙이 있다.

`Trace`의 `~Trace()`는 소멸자다. 여기서는 객체 정리가 시작되는 시점을 출력하는 데만 사용한다. `std::string`은 문자열을 보유하는 값 타입이며 `make_label()`은 문자열 값을 반환한다. 지역 문자열에서 빌린 `c_str()` 포인터는 원래 문자열이 파괴된 뒤의 접근에 사용하면 안 된다.

## 실행 예제

`inside`, `leaving: inner`, `after block`, `leaving: outer`가 어떤 순서로 나올지 적는다. `make_label()`이 끝난 뒤 `label`을 읽을 수 있는 이유도 생각해 본다.

```cpp
--8<-- "examples/cpp/08.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/08.cpp -o "$lab_dir/lifetime"
"$lab_dir/lifetime"
```

```text
--8<-- "examples/cpp/expected/08.txt"
```

안쪽 블록이 끝날 때 `inner`를 정리한다. `label`은 호출자가 받은 문자열 값으로 바깥 블록에 있고, 그 뒤에도 읽을 수 있다. 바깥 블록이 끝날 때 `outer`의 정리 로그가 마지막에 나온다.

`return local;`에서는 이름 있는 지역 객체를 결과 객체에 직접 만드는 최적화(NRVO)로 복사·이동을 생략할 수 있다. NRVO가 적용되지 않으면 `const`가 없는 지역 문자열 `local`에서 결과 객체로 암시적으로 이동한다. 어느 경우든 호출자의 `label`이 문자열 값을 보유한다.

## 시스템 및 CPU 관점

메모리 주소에 예전의 바이트가 남아 있다는 사실로 객체의 수명을 판단할 수 없다. 예제는 파괴가 끝난 객체를 검사하지 않고, 정리 과정에서 안전한 출력만 기록한다.

## 실습 및 해설

실습마다 `cp examples/cpp/08.cpp "$lab_dir/lifetime-lab.cpp"`로 복사한다. 실행 예제 명령에서 소스를 사본으로 바꾸어 실행한다.

## 참고 자료

- [N4861 [basic.life] — 객체 수명과 저장 공간](https://timsong-cpp.github.io/cppwp/n4861/basic.life) · [N4861 [stmt.dcl] — 블록에서 자동 객체 파괴](https://timsong-cpp.github.io/cppwp/n4861/stmt.dcl)

## 심화 교재: 객체 수명과 저장 공간

### 동작 모델

```mermaid
flowchart LR
    A["알맞은 저장 공간"] --> B["초기화 완료"]
    B --> C["살아 있는 객체 사용"]
    C --> D["소멸자 호출 시작"]
```

### 독립 컴파일러 실험

#### 실험 1

최적화 수준을 바꿔도 외부에 보이는 로그의 순서가 유지되는지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/08.cpp -o "$lab_dir/lifetime-$opt"
  "$lab_dir/lifetime-$opt" > "$lab_dir/lifetime-$opt.txt"
done
diff -u "$lab_dir/lifetime-O0.txt" "$lab_dir/lifetime-O2.txt"
```

#### 실험 2

Linux에서 ASan/UBSan과 함께 원본의 정리 경로를 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/cpp/08.cpp -o "$lab_dir/lifetime-sanitized"
"$lab_dir/lifetime-sanitized" > "$lab_dir/lifetime-sanitized.txt"
diff -u examples/cpp/expected/08.txt "$lab_dir/lifetime-sanitized.txt"
```

#### 실험 3

GCC에서 `-fno-elide-constructors`로 선택적 복사·이동 생략을 끄고, NRVO 없이도 호출자가 반환된 문자열을 읽고 같은 로그를 출력하는지 확인한다.

```bash
c++ -std=c++20 -O0 -Wall -Wextra -Werror -pedantic -fno-elide-constructors \
  examples/cpp/08.cpp -o "$lab_dir/lifetime-no-elide"
"$lab_dir/lifetime-no-elide" > "$lab_dir/lifetime-no-elide.txt"
diff -u examples/cpp/expected/08.txt "$lab_dir/lifetime-no-elide.txt"
```

### CPU 실행 및 성능 분석

컴파일러는 관찰 가능한 동작이 같다면 별도 저장이나 복사를 줄일 수 있다. 소멸자의 출력 순서가 그대로인지는 실행 결과로 비교할 수 있다.

### 난이도별 실습 및 해설

??? question "초급. 안쪽 객체를 하나 더 만들기"
    `const Trace inner{"inner"};` 바로 다음에 `const Trace second{"second"};`를 추가한다. 두 정리 메시지의 순서를 먼저 적는다.

    ??? success "해설"
        `leaving: second` 다음에 `leaving: inner`가 나온다. 같은 블록의 자동 객체를 초기화가 끝난 순서의 역순으로 정리한다.

??? question "중급. 이름 없는 임시 객체의 정리 시점 보기"
    안쪽 출력 직전에 `Trace{"temporary"};`를 한 문장으로 추가하고 실행한다.

    ??? success "해설"
        `leaving: temporary`가 `inside`보다 먼저 나온다. 이 임시는 해당 문장의 전체 표현식이 끝날 때 파괴된다. [05강 참조](references.md)에서는 임시에 직접 결합한 지역 참조가 수명을 연장하는 경우를 다뤘다.

??? question "고급. 반환하는 문자열 값 바꾸기"
    `make_label()`의 지역 문자열을 `ready`로 바꾼다. 함수가 끝나도 두 출력에서 새 문자열을 사용할 수 있는지 확인한다.

    ??? success "해설"
        `inside: ready`와 `after block: ready`가 출력된다. 호출자는 문자열 값을 갖고 있다. 지역 문자열의 주소나 `c_str()`을 반환해 같은 실험을 하면 수명 계약이 달라진다. 그 경우에는 반환 포인터를 읽는 실험을 하지 않는다.

### 참고 자료

- [N4861 [class.temporary] — 임시 객체의 파괴](https://timsong-cpp.github.io/cppwp/n4861/class.temporary) · [N4861 [class.cdtor] — 생성·파괴 중 접근](https://timsong-cpp.github.io/cppwp/n4861/class.cdtor)
- [N4861 [class.copy.elision] — 선택적 복사·이동 생략과 암시적 이동](https://timsong-cpp.github.io/cppwp/n4861/class.copy.elision) · [GCC 옵션 설명](https://gcc.gnu.org/onlinedocs/gcc/C_002b_002b-Dialect-Options.html#index-fno-elide-constructors)
- [09강 클래스](classes.md)에서 객체의 인터페이스를, [11강 소멸자](destructors.md)에서 파괴 순서와 자원 정리를 더 살펴본다.

## 확인 퀴즈

??? question "Q1. 이전 데이터가 메모리에 남아 있으면 객체도 살아 있는가?"
    ??? success "정답과 해설"
        객체의 수명은 초기화와 파괴 같은 언어 규칙으로 판단한다. 메모리에 남은 바이트만으로 판단할 수 없다.

??? question "Q2. 안쪽 객체의 정리 로그는 언제 나오는가?"
    ??? success "정답과 해설"
        안쪽 블록을 벗어날 때 나온다. 따라서 바깥 블록의 다음 출력보다 앞선다.

??? question "Q3. make_label이 끝나도 label을 읽을 수 있는 이유는?"
    ??? success "정답과 해설"
        함수가 문자열 값을 반환하고 호출자의 `label`이 그 값을 보유한다.

??? question "Q4. 이름 없는 임시에 참조를 결합하지 않으면 이 예제에서 언제 파괴되는가?"
    ??? success "정답과 해설"
        `Trace{"temporary"};`에 해당하는 전체 표현식이 끝날 때 파괴된다.
