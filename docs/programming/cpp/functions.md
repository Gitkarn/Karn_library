# 03. 함수

[02강 const와 constexpr](const-and-constexpr.md)에서는 `square(side)`로 제곱을 계산하고 반환값을 `measured`에 저장했다. 이번에는 `next_value(score)`로 값을 받아 쓰고, `increase(score)`로 호출자의 변수를 직접 바꾼다.

## 학습 목표

- 함수 정의에서 반환 타입, 매개변수, 본체를 찾고 호출 결과를 추적한다.
- 값 매개변수와 참조 매개변수가 호출자의 값을 어떻게 바꾸는지 비교한다.
- 반환값 대입과 참조를 통한 갱신을 코드와 출력으로 구분한다.

## 핵심 개념

`unsigned next_value(unsigned value)`는 `unsigned`를 받아 `unsigned`를 반환한다. 호출에서 괄호 안의 `score`가 인자이고, 함수 선언에서 `value`가 매개변수다.

| 선언 | 매개변수가 사용하는 객체 | 호출 결과 |
|---|---|---|
| `unsigned next_value(unsigned value)` | 인자 값으로 초기화한 별도 객체 | 계산값을 `return`으로 넘긴다. |
| `void increase(unsigned& value)` | 호출자의 객체에 결합한 참조 | 결과값을 반환하지 않고 결합한 객체를 바꾼다. |

## 실행 예제

`score`가 `3`일 때 첫 호출의 반환값과 두 호출 뒤의 `score`를 각각 예측한다.

```cpp
--8<-- "examples/cpp/03.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/03.cpp -o "$lab_dir/functions"
"$lab_dir/functions"
```

```text
--8<-- "examples/cpp/expected/03.txt"
```

첫 호출에서 `value`가 `4`가 되고 그 값이 `result`로 돌아온다. 별도 객체인 `score`는 아직 `3`이다. 두 번째 호출의 `value`는 `score`에 결합하므로 `score` 자체가 `4`가 된다.

## 시스템 및 CPU 관점

ABI는 컴파일된 함수끼리 인자와 결과를 어느 레지스터나 메모리로 주고받는지 정한다. 인라이닝으로 호출 명령이 사라져도, 출력에서 확인한 값 전달과 참조 전달의 의미는 유지된다.

## 실습 및 해설

예상값을 먼저 적고 아래 수준별 실습을 각각 원본 사본에 적용한다. 빌드할 때 실행 예제 명령의 소스 경로를 사본으로 바꾼다.

## 참고 자료

- [N4861 [expr.call] — 호출 및 매개변수 초기화](https://timsong-cpp.github.io/cppwp/n4861/expr.call)
- [N4861 [stmt.return] — 반환](https://timsong-cpp.github.io/cppwp/n4861/stmt.return)

## 심화 교재: 함수와 인자 전달

### 동작 모델

```mermaid
flowchart LR
    A["인자 평가"] --> B{"매개변수 타입"}
    B -->|값| C["별도 객체 초기화"]
    B -->|참조| D["기존 객체에 결합"]
    C --> E["본문 실행과 반환"]
    D --> E
```

### 독립 컴파일러 실험

#### 실험 1

엄격 경고로 최적화 수준만 바꿔 출력이 같은지 비교한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/03.cpp -o "$lab_dir/functions-$opt"
  "$lab_dir/functions-$opt" > "$lab_dir/functions-$opt.txt"
done
diff -u "$lab_dir/functions-O0.txt" "$lab_dir/functions-O2.txt"
```

#### 실험 2

같은 원본의 어셈블리를 생성한다. 컴파일러가 함수의 본문을 호출 위치에 펼칠 수 있으므로 `main` 안에 두 호출 명령이 모두 남는다고 가정하지 않는다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -O2 -S examples/cpp/03.cpp -o "$lab_dir/functions.s"
```

### CPU 실행 및 성능 분석

AAPCS64와 같은 ABI는 작은 정수와 주소를 레지스터로 전달할 수 있다. 참조는 다른 이름으로 같은 객체에 접근할 수 있으므로 복사를 피하더라도 항상 빠르다고 단정할 수 없다. 큰 객체의 전달 비용은 복사·이동·최적화 여부에 따라 달라진다. 이 예제에서 `unsigned`의 최댓값에 `++`를 적용하면 `0`이 된다. 예를 들어 `int n = INT_MAX;`로 초기화한 뒤 `++n`을 실행하면 연산의 결과가 `int`의 표현 범위를 넘으므로 정의되지 않은 동작이다.

### 난이도별 실습 및 해설

??? question "초급. 시작값을 0으로 바꾸기"
    `cp examples/cpp/03.cpp "$lab_dir/functions-lab.cpp"`로 복사하고 `score = 3u`를 `score = 0u`로 바꾼다. 사본을 컴파일하고 두 줄을 확인한다.

    ??? success "해설"
        첫 줄은 `returned=1 score=0`이고, 두 번째 줄의 `score`는 `1`이다. 첫 호출은 매개변수의 값만 바꾼다.

??? question "중급. 반환값을 원래 변수에 넣기"
    원본 사본에서 첫 번째 출력 뒤에 `score = result;`를 추가한다. 두 번째 출력의 `score`를 예측하고 실행한다.

    ??? success "해설"
        대입으로 `score`가 `4`가 된 뒤 참조를 통한 증가가 한 번 더 일어나므로 `5`가 출력된다.

??? question "고급. 같은 객체를 읽는 const 참조"
    원본 사본에서 `score` 선언 뒤에 `const unsigned& view = score;`를 추가한다. `increase(score);` 뒤에 다음 줄을 넣고 실행한다.

    ```cpp
    std::cout << "view=" << view << '\n';
    ```

    ??? success "해설"
        `view=4`가 출력된다. `view`를 통해서는 값을 바꿀 수 없지만, 다른 이름이 같은 객체를 바꾸면 `view`가 읽는 값도 바뀐다. [05강 참조](references.md)에서 결합과 수명 규칙을 다룬다.

### 참고 자료

- [N4861 [dcl.init.ref] — 참조 초기화](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref) · [AAPCS64 인자 전달 규약](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [N4861 [basic.fundamental] — 정수 타입과 산술 범위](https://timsong-cpp.github.io/cppwp/n4861/basic.fundamental)
- [04강 오버로딩](overloading.md)에서 같은 이름의 함수 중 하나를 선택한다. [23강 람다](lambdas.md)에서 람다를 다룬다.

## 확인 퀴즈

??? question "Q1. 첫 호출이 돌려준 4는 어디에 저장되는가?"
    ??? success "정답과 해설"
        `result`가 반환값으로 초기화된다. `score`에는 이 호출이 값을 저장하지 않는다.

??? question "Q2. increase의 반환 타입 void는 무엇을 뜻하는가?"
    ??? success "정답과 해설"
        호출식에서 결과값을 받지 않는다. 원본 변경은 참조 매개변수를 통해 이뤄진다.

??? question "Q3. 반환값을 호출자의 변수에 반영하려면?"
    ??? success "정답과 해설"
        `score = next_value(score);`처럼 호출자가 반환값을 대입할 수 있다.

??? question "Q4. const 참조로 읽는 값은 항상 일정한가?"
    ??? success "정답과 해설"
        다른 이름이 원래 객체를 바꿀 수 있다. 예제의 `view`는 같은 객체의 새 값을 읽는다.
