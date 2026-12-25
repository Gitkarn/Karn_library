# 04. 오버로딩

## 학습 목표

- 같은 이름의 일반 함수에서 인자 타입이 후보 선택에 영향을 주는 방식을 추적한다.
- 정확한 일치와 승격을 출력에서 구분한다.
- 어느 후보도 더 낫지 않은 호출의 컴파일 진단을 읽고 인자 타입을 명시해 복구한다.

## 핵심 개념

[03강 함수](functions.md)에서는 이름마다 함수 하나를 정의했다. 같은 이름에 서로 다른 매개변수 목록을 가진 일반 함수가 있으면 호출식의 인자를 보고 알맞은 후보를 정한다. 이 예제의 후보는 `choose(int)`와 `choose(double)`이다.

| 인자 | 선택 | 이유 |
|---|---|---|
| `3` | `choose(int)` | `int`가 정확히 일치한다. |
| `3.5` | `choose(double)` | 접미사 없는 실수 리터럴은 `double`이다. |
| `small` (`const short`) | `choose(int)` | `short`에서 `int`로의 승격이 `double`로의 변환보다 우선한다. |

반환 타입만 다른 일반 함수는 같은 매개변수 목록으로 오버로드할 수 없다. 이 예제에서 결과를 담을 변수의 타입이 `choose`의 후보 선택을 결정하지 않는다.

## 실행 예제

세 호출의 출력에 `int`와 `double` 중 무엇이 붙을지 먼저 적어 본다. 레이블은 실제로 선택된 함수가 출력한다.

```cpp
--8<-- "examples/cpp/04.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/04.cpp -o "$lab_dir/overloading"
"$lab_dir/overloading"
```

```text
--8<-- "examples/cpp/expected/04.txt"
```

각 호출은 인자 타입으로 후보를 선택하고 값을 반환한다. 호출자 쪽에서 별도 문장으로 반환값을 출력한다.

## 시스템 및 CPU 관점

일반 함수의 오버로드 선택은 컴파일할 때 끝난다. 툴체인은 오버로드를 목적 파일에서 구분하기 위해 함수 이름과 매개변수 타입을 심볼에 인코딩할 수 있다. 이 이름 형식은 ABI가 정한다.

## 실습 및 해설

아래 수준별 실습마다 적용할 변경과 예상 결과를 먼저 적는다. 정상 실행과 컴파일 실패가 필요한 실험은 각자 사본에서 진행한다.

## 참고 자료

- [N4861 [over.load] — 오버로드 선언](https://timsong-cpp.github.io/cppwp/n4861/over.load)
- [N4861 [over.match.best] — 최적 후보](https://timsong-cpp.github.io/cppwp/n4861/over.match.best) · [N4861 [over.ics.rank] — 변환 순위](https://timsong-cpp.github.io/cppwp/n4861/over.ics.rank)

## 심화 교재: 오버로딩과 이름 맹글링

### 동작 모델

```mermaid
flowchart LR
    A["이름으로 후보 수집"] --> B["인자를 받을 수 있는 후보 선별"]
    B -->|없음| F["호출 가능한 후보 없음"]
    B --> C{"가장 좋은 후보가 하나인가?"}
    C -->|예| D["선택된 함수 호출"]
    C -->|최선 동률| E["모호한 호출 진단"]
```

### 독립 컴파일러 실험

#### 실험 1

GNU 도구가 있는 환경에서는 `nm -C`로 두 목적 파일 심볼을 사람이 읽을 수 있게 표시한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -O0 -c examples/cpp/04.cpp -o "$lab_dir/overloading.o"
nm -C "$lab_dir/overloading.o" | grep -E 'choose\((int|double)\)'
```

주소와 순서는 달라질 수 있다. `choose(int)`와 `choose(double)`를 찾는다.

#### 실험 2

다음 코드를 `"$lab_dir/ambiguous.cpp"`에 저장한다. 이 파일은 컴파일 진단만 확인한다.

```cpp
int choose(int value);
double choose(double value);

int main() {
    choose(3u);
}
```

```bash
LC_ALL=C c++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only "$lab_dir/ambiguous.cpp"
```

`3u`는 `unsigned int`다. 이 후보 집합에서 `int`와 `double`로 가는 변환은 둘 다 conversion 순위이며 더 나은 후보가 없어 컴파일러가 모호하다고 진단한다. 실패한 파일을 링크하거나 실행하는 단계는 없다.

### CPU 실행 및 성능 분석

선택된 매개변수·반환 타입은 해당 ABI의 레지스터 사용에 영향을 줄 수 있다. 예를 들어 정수와 부동소수점은 서로 다른 레지스터를 쓸 수 있다. 후보 비교에는 소스 호출의 타입과 변환 순위를 사용한다.

### 난이도별 실습 및 해설

??? question "초급. 실수 리터럴을 정수로 바꾸기"
    `cp examples/cpp/04.cpp "$lab_dir/overloading-lab.cpp"`로 복사하고 `choose(3.5)`만 `choose(3)`으로 바꾼다. 사본을 빌드하고 두 번째 줄을 확인한다.

    ??? success "해설"
        두 번째 줄은 `int: 3`이다. 결과를 `double fraction`에 저장하지만, 그 변수의 타입은 이미 정해진 후보를 바꾸지 않는다.

??? question "중급. float에서 승격되는 후보 확인하기"
    원본 사본의 `const short small = 2;`와 그 결과를 받는 줄을 아래 두 줄로 바꾼다. 세 번째 줄을 예측하고 실행한다.

    ```cpp
    const float small = 2.5f;
    const double promoted = choose(small);
    ```

    ??? success "해설"
        세 번째 줄은 `double: 2.5`다. `float`에서 `double`로의 승격이 `int`로의 변환보다 우선한다.

??? question "고급. 모호한 호출에서 원하는 타입을 명시하기"
    실험 2의 호출을 `choose(static_cast<double>(3u));`로 바꿔 같은 `-fsyntax-only` 명령을 실행한다.

    ??? success "해설"
        인자 타입을 `double`로 정했으므로 `choose(double)`가 정확히 일치한다. 컴파일 진단이 사라진다. 이 사본에는 선언만 있으므로 계속 구문 검사만 한다.

### 참고 자료

- [N4861 [over.match.viable] — 인자를 받을 수 있는 후보](https://timsong-cpp.github.io/cppwp/n4861/over.match.viable)
- [05강 참조](references.md)에서 참조가 인자에 결합하는 규칙을 배운다. [09강 클래스](classes.md)에서 멤버 함수를, [23강 람다](lambdas.md)에서 호출할 수 있는 람다 객체를 살펴본다.

## 확인 퀴즈

??? question "Q1. choose(3.5)에서 선택되는 후보는?"
    ??? success "정답과 해설"
        `choose(double)`이다. 인자가 `double`이라 정확히 일치한다.

??? question "Q2. short 인자를 넣으면 왜 int 후보가 선택되는가?"
    ??? success "정답과 해설"
        `short`에서 `int`로 가는 승격이 `double`로 가는 변환보다 우선한다.

??? question "Q3. 인자가 unsigned int일 때 두 후보가 모호하면 무엇을 바꿀 수 있는가?"
    ??? success "정답과 해설"
        원하는 매개변수 타입으로 인자를 명시적으로 변환해 한 후보를 정확히 일치시킬 수 있다.

??? question "Q4. 같은 매개변수 목록에 반환 타입만 다르면 오버로드가 되는가?"
    ??? success "정답과 해설"
        일반 함수는 반환 타입만 다르게 해서 오버로드할 수 없다. 매개변수 타입이나 개수 등에서 구별이 필요하다.
