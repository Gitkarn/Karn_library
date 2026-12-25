# 06. 포인터

## 학습 목표

- `nullptr`로 시작한 포인터에 배열 첫 원소의 주소를 저장한다.
- 주소와 원소 수를 함께 전달하고, 읽기 전에 인덱스를 검사한다.
- 널이 아닌 포인터에도 대상의 수명과 범위가 필요함을 설명한다.

## 핵심 개념

[05강 참조](references.md)의 참조는 초기화 뒤 결합한 대상을 바꿀 수 없다. 포인터 변수는 다른 주소를 대입하거나 `nullptr`를 저장할 수 있다. `&values[0]`는 첫 원소의 주소이고, 함수에 인자로 넘긴 배열 이름 `values`도 첫 원소를 가리키는 포인터로 변환된다.

`const int*`는 그 포인터를 통해 `int`를 읽을 수 있게 한다. 예제의 `show_at`은 배열의 소유자가 아니다. 호출자는 `data`부터 `length`개 원소가 살아 있고 읽을 수 있게 유지해야 한다. 널이면 읽기를 거절한다. 널 검사가 길이나 수명을 확인해 주지는 않는다.

## 실행 예제

포인터가 널일 때, 첫 원소와 마지막 원소, 배열 끝 다음 인덱스에서 각각 출력할 결과를 예상한다.

```cpp
--8<-- "examples/cpp/06.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/06.cpp -o "$lab_dir/pointers"
"$lab_dir/pointers"
```

```text
--8<-- "examples/cpp/expected/06.txt"
```

첫 요청에서 `selected`는 널이다. 첫 원소 주소를 저장한 뒤 인덱스 `0`과 `2`는 읽을 수 있다. 인덱스 `3`은 길이와 같으므로 배열 접근 전에 반환한다. 배열 끝 바로 다음 포인터는 같은 배열 경계에서 만들 수 있지만 원소를 가리키지 않는다.

## 시스템 및 CPU 관점

`data[index]`는 `*(data + index)`에 해당한다. 주소 계산은 원소 크기를 반영한다. 기계 명령이 배열 길이를 자동으로 알아내지 않으므로 프로그램이 제공받은 인덱스와 길이를 먼저 비교한다.

## 실습 및 해설

각 실습은 `cp examples/cpp/06.cpp "$lab_dir/pointers-lab.cpp"`로 원본을 복사해 시작한다. 실행 예제 명령에서 사본을 빌드하고 예측한 줄과 비교한다.

## 참고 자료

- [N4861 [conv.array] — 배열 이름에서 포인터로 변환](https://timsong-cpp.github.io/cppwp/n4861/conv.array)
- [N4861 [expr.add] — 포인터 산술의 범위](https://timsong-cpp.github.io/cppwp/n4861/expr.add)

## 심화 교재: 포인터와 비소유 접근

### 동작 모델

```mermaid
flowchart LR
    A["주소·길이·인덱스"] --> B{"주소가 널 또는 인덱스가 범위 밖?"}
    B -->|예| C["읽기 거절"]
    B -->|아니오| D["살아 있는 원소 읽기"]
```

### 독립 컴파일러 실험

#### 실험 1

최적화 수준을 바꿔 같은 요청 순서에서 출력이 유지되는지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/06.cpp -o "$lab_dir/pointers-$opt"
  "$lab_dir/pointers-$opt" > "$lab_dir/pointers-$opt.txt"
done
diff -u "$lab_dir/pointers-O0.txt" "$lab_dir/pointers-O2.txt"
```

#### 실험 2

호스트 어셈블리를 생성한다. 조건과 읽기 명령의 배치는 대상과 최적화에 따라 달라질 수 있다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -O2 -S examples/cpp/06.cpp -o "$lab_dir/pointers.s"
```

### CPU 실행 및 성능 분석

널 검사는 보관 중인 포인터가 유효 수명에 있는지 판별하지 못한다. 연결된 객체를 추적할 때 다음 주소가 앞선 읽기 결과에 의존할 수도 있다. 이 실습의 성공 기준은 요청마다 올바르게 읽거나 거절하는 것이다.

### 난이도별 실습 및 해설

??? question "초급. 한 원소를 추가한 뒤 경계 확인하기"
    배열 끝에 `19`를 추가하고 실행한다. 길이를 계산하는 코드는 그대로 둔다.

    ??? success "해설"
        마지막 두 줄은 `index 3: 19`, `index 4: unavailable`이다. 길이가 하나 늘어 유효한 마지막 인덱스도 하나 증가했다.

??? question "중급. 배열의 뒷부분을 빌려 주기"
    마지막 요청 뒤에 다음 두 줄을 추가한다. 새 범위에서 인덱스 `0`이 어느 원소인지 예상한다.

    ```cpp
    show_at(values + 1, length - 1, 0);
    show_at(values + 1, length - 1, length - 1);
    ```

    ??? success "해설"
        `index 0: 11`과 `index 2: unavailable`이 추가된다. 시작 주소를 한 칸 옮겼으므로 읽을 수 있는 원소 수도 하나 줄인다.

??? question "고급. 끝 바로 다음 주소와 빈 범위"
    마지막 요청 뒤에 아래 두 줄을 추가한다. 이 포인터를 넘겨도 배열 원소를 읽지 않는 이유를 확인한다.

    ```cpp
    const int* end = values + length;
    show_at(end, 0, 0);
    ```

    ??? success "해설"
        `index 0: unavailable`이 추가된다. `end`는 널이 아니지만 읽을 원소가 없다. 길이가 `0`이라 접근 전에 반환한다.

### 참고 자료

- [N4861 [basic.life] — 객체 수명과 접근](https://timsong-cpp.github.io/cppwp/n4861/basic.life) · [N4861 [span.overview] — 비소유 연속 범위](https://timsong-cpp.github.io/cppwp/n4861/span.overview)
- [07강 스코프](scope.md)에서 이름을 쓸 수 있는 범위를, [08강 객체 수명](object-lifetime.md)에서 대상이 살아 있는 기간을 구분한다.
- [11강 소멸자](destructors.md)의 `delete`와 [15강 스마트 포인터](smart-pointers.md)의 소유권을 이어서 살펴본다. `std::span`은 길이를 함께 표현하는 비소유 범위이며 C++20의 첨자 연산이 자동 경계 검사를 보장하지 않는다.

## 확인 퀴즈

??? question "Q1. 배열 이름을 함수에 포인터로 넘길 때 길이도 전달되는가?"
    ??? success "정답과 해설"
        첫 원소를 가리키는 포인터로 변환된다. 원소 수는 별도 인자로 전달한다.

??? question "Q2. 길이와 같은 인덱스를 읽어도 되는가?"
    ??? success "정답과 해설"
        유효한 인덱스는 길이보다 작다. 길이와 같은 인덱스는 이 예제에서 거절된다.

??? question "Q3. 널이 아니면 항상 유효한 원소를 가리키는가?"
    ??? success "정답과 해설"
        원소의 수명이 유지되어야 하고 범위에도 들어야 한다. 끝 바로 다음 주소는 널이 아니지만 원소가 없다.

??? question "Q4. 배열의 둘째 원소부터 빌려 줄 때 주소와 개수는 어떻게 변하는가?"
    ??? success "정답과 해설"
        첫 원소 주소에 `1`을 더하고 원래 길이에서 `1`을 뺀다. 예제처럼 원래 길이가 적어도 1이어야 한다.
