# 07. 스코프

[06강 포인터](pointers.md)에서는 포인터로 읽는 동안 대상 객체가 살아 있어야 한다는 점을 살펴봤다. 이번에는 이름을 쓸 수 있는 범위인 스코프를 객체 수명과 구분한다.

## 학습 목표

- 중괄호로 만든 블록에서 한정하지 않은 이름이 어느 선언을 찾는지 추적한다.
- `namespace::이름`으로 이름을 한정하고 중첩 블록의 가림과 구분한다.
- 바깥 이름이 가려지는 동안에도 바깥 객체가 살아 있음을 설명한다.

## 핵심 개념

스코프는 이름이 쓰일 수 있는 소스 범위다. 이름 탐색은 해당 위치의 코드에서 어느 선언을 뜻하는지 결정한다.

중첩 블록에서 같은 이름을 다시 선언하면 블록 안에서는 안쪽 선언을 찾는다. 그 뒤 바깥 블록으로 돌아가면 바깥 선언을 다시 찾는다. `settings::value`처럼 한정하면 그 네임스페이스에서 이름을 찾을 수 있다. 함수 이름이 여러 후보를 찾으면 [04강 오버로딩](overloading.md)의 선택 규칙을 적용할 수 있다.

## 실행 예제

`value`가 세 번 선언돼 있다. 안쪽의 한정하지 않은 이름, `settings::value`, 마지막 바깥 이름이 읽을 값을 차례로 예측한다.

```cpp
--8<-- "examples/cpp/07.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/07.cpp -o "$lab_dir/scope"
"$lab_dir/scope"
```

```text
--8<-- "examples/cpp/expected/07.txt"
```

첫 줄은 안쪽 선언 `2`를, 둘째 줄은 네임스페이스의 `9`를 읽는다. 마지막 줄의 `1`은 계속 살아 있던 바깥 객체의 값이다.

## 시스템 및 CPU 관점

컴파일러는 이름을 번역 중에 찾는다. 이름마다 실행 시 검색을 하는 것이 아니므로, 고정값은 생성한 명령에서 상수로 남을 수도 있다.

## 실습 및 해설

실습마다 원본을 `cp examples/cpp/07.cpp "$lab_dir/scope-lab.cpp"`로 복사한다. 실행 예제의 빌드 명령으로 사본을 컴파일하고 예상값을 대조한다.

## 참고 자료

- [N4861 [basic.scope.block] — 블록 스코프](https://timsong-cpp.github.io/cppwp/n4861/basic.scope.block) · [N4861 [basic.lookup] — 이름 탐색](https://timsong-cpp.github.io/cppwp/n4861/basic.lookup)

## 심화 교재: 스코프와 이름 탐색

### 동작 모델

```mermaid
flowchart LR
    A["이름 사용"] --> B{"한정 이름인가?"}
    B -->|예| C["지정한 곳에서 탐색"]
    B -->|아니오| D["현재 블록부터 탐색"]
```

### 독립 컴파일러 실험

#### 실험 1

같은 소스를 두 최적화 수준에서 실행해 어떤 이름을 읽는지가 그대로인지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/07.cpp -o "$lab_dir/scope-$opt"
  "$lab_dir/scope-$opt" > "$lab_dir/scope-$opt.txt"
done
diff -u "$lab_dir/scope-O0.txt" "$lab_dir/scope-O2.txt"
```

#### 실험 2

GCC의 `-Wshadow`로 의도적인 이름 가림을 확인한다. 이 진단 실험에서는 해당 경고만 오류로 승격하지 않는다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -Wshadow -Wno-error=shadow \
  -fsyntax-only examples/cpp/07.cpp
```

### CPU 실행 및 성능 분석

이름을 가리는 것만으로 바깥 객체가 파괴되지는 않는다. 블록을 빠져나갈 때 자동 객체가 파괴되는 순서는 스코프에 있는 이름을 찾는 규칙과 별개다.

### 난이도별 실습 및 해설

??? question "초급. 안쪽 값만 5로 바꾸기"
    사본의 `int value = 2;`를 `int value = 5;`로 바꾸고 실행한다.

    ??? success "해설"
        `inner: 5`만 달라진다. `qualified: 9`와 `outer: 1`은 다른 선언을 읽는다.

??? question "중급. 안쪽 이름을 바깥 이름과 다르게 짓기"
    안쪽 선언과 `inner:`를 찍는 식의 `value`만 `inner_value`로 바꾼다. 다시 실행한 후 실험 2에서 소스 경로를 사본으로 바꿔 진단을 확인한다.

    ??? success "해설"
        출력은 그대로다. 안쪽 이름이 더 이상 바깥 이름을 가리지 않으므로 `-Wshadow`의 가림 경고가 사라진다.

??? question "고급. 가려진 바깥 객체를 참조로 갱신하기"
    원본 사본에서 바깥 선언 바로 뒤에 `int& outer = value;`를 추가한다. 안쪽 블록의 마지막에 `outer = 8;`을 추가하고 마지막 출력을 예상한다.

    ??? success "해설"
        `outer: 8`이 나온다. `outer`는 안쪽 `value`가 선언되기 전에 바깥 객체에 결합했다. 안쪽에서 가려져도 참조의 결합은 유지된다.

### 참고 자료

- [N4861 [basic.lookup.qual] — 한정 이름 탐색](https://timsong-cpp.github.io/cppwp/n4861/basic.lookup.qual) · [N4861 [basic.lookup.argdep] — 인자 의존 탐색](https://timsong-cpp.github.io/cppwp/n4861/basic.lookup.argdep)
- 클래스 스코프는 [09강 클래스](classes.md), 이름과 객체 수명의 차이는 [08강 객체 수명](object-lifetime.md)에서 이어서 다룬다.

## 확인 퀴즈

??? question "Q1. 안쪽 value가 바깥 value를 가리면 바깥 객체가 사라지는가?"
    ??? success "정답과 해설"
        가림은 안쪽 위치에서 어느 선언을 찾는지에 영향을 준다. 바깥 객체는 바깥 블록에 계속 살아 있다.

??? question "Q2. settings::value는 어느 선언을 찾는가?"
    ??? success "정답과 해설"
        이름을 한정했으므로 `settings` 네임스페이스의 선언을 찾는다.

??? question "Q3. 안쪽 블록을 벗어나면 마지막 value는 무엇인가?"
    ??? success "정답과 해설"
        바깥 블록의 선언을 찾아 값 `1`을 읽는다.

??? question "Q4. 가림 경고가 곧 문법 오류라는 뜻인가?"
    ??? success "정답과 해설"
        예제의 중첩 선언은 유효하다. `-Wshadow`는 같은 이름이 바깥 선언을 가리는 곳을 알려 준다.
