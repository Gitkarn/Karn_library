# 25. Ranges

[22. 알고리즘](algorithms.md)에서는 탐색이나 복사를 라이브러리 함수에 맡겼고, [23. 람다](lambdas.md)에서는 연산과 조건을 값으로 전달했다. 이번에는 컨테이너를 통째로 알고리즘에 전달하고, 변환과 필터를 조합한 뒤 현재 값을 읽거나 결과를 따로 저장한다.

## 학습 목표

- `std::ranges::find`에서 범위와 프로젝션을 사용해 구조체의 필드를 검색한다.
- `views::transform`과 `views::filter`를 조합하고, 순회와 결과 복사의 시점을 구분한다.
- 원본을 참조하는 뷰 및 반복자의 수명과 값을 소유하는 복사본의 수명을 구분한다.

## 핵심 개념

### 범위를 받는 알고리즘과 읽을 때 계산하는 뷰

범위는 순회를 시작할 위치와 끝을 판단할 방법을 제공한다. 끝 표지(sentinel)는 시작 반복자와 타입이 다를 수 있다. `std::ranges::find(readings, 21, &Reading::value)`의 마지막 인자는 **프로젝션(projection)**이다. 각 `Reading`의 `value`를 비교하고, 찾으면 필드가 속한 원소의 반복자를 얻는다. [N4861 [range.range]](https://timsong-cpp.github.io/cppwp/n4861/range.range) · [N4861 [alg.find]](https://timsong-cpp.github.io/cppwp/n4861/alg.find)

`views::transform`은 원소를 읽을 때 람다를 적용하고, `views::filter`는 범위를 순회하면서 조건을 만족하는 원소를 찾는다. `|`로 연결해도 그 자리에서 변환된 값의 벡터를 만들지 않는다. 예제는 먼저 변환하고 그 결과를 기준으로 필터링한다. `keep`의 `[minimum]`은 기준값을 복사하며, 원본 벡터의 수명은 별도로 관리한다. [N4861 [range.transform]](https://timsong-cpp.github.io/cppwp/n4861/range.transform) · [N4861 [range.filter]](https://timsong-cpp.github.io/cppwp/n4861/range.filter)

### 원본을 관찰하기와 결과를 보관하기

| 대상 | 예제에서 유지하는 것 | 원본이 사라진 뒤 |
|---|---|---|
| `calibrated` | 살아 있는 `readings`를 참조해 값을 읽을 때 두 배로 변환한다. | 순회하려면 원본이 살아 있어야 하므로 안쪽 블록에서만 사용한다. |
| `selected` | 변환 뷰에 조건을 적용해 선택된 값을 순회한다. | 원본을 읽는 데 의존하므로 안쪽 블록에서만 사용한다. |
| `snapshot` | `std::ranges::copy`와 `std::back_inserter`로 넣은 `int` 값을 직접 소유한다. | 안쪽 블록이 끝난 뒤에도 기존 값을 읽을 수 있다. |

이 파이프라인은 lvalue 컨테이너를 참조한다. 뷰마다 원본을 보관하는 방식이 다르며, 자체 값을 저장하는 `std::ranges::single_view`도 있다. [N4861 [range.all]](https://timsong-cpp.github.io/cppwp/n4861/range.all) · [N4861 [range.single]](https://timsong-cpp.github.io/cppwp/n4861/range.single)

## 실행 예제

`readings[1].value`를 바꾸면 어느 출력이 달라질지 먼저 예측한다. 두 `static_assert`는 이름 있는 벡터와 임시 벡터에서 탐색 결과의 타입을 비교한다.

```cpp
--8<-- "examples/cpp/25.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/25.cpp -o "$lab_dir/cpp25"
"$lab_dir/cpp25"
```

예상 출력

```text
--8<-- "examples/cpp/expected/25.txt"
```

## 시스템 및 CPU 관점

뷰를 사용하면 변환 중간 결과를 담는 벡터 없이 순회할 수 있다. 반복해서 순회하면 변환도 다시 수행한다. 결과를 복사하면 추가 저장소가 필요하지만 이후에는 그 결과를 재사용할 수 있다. 필터의 `begin()`은 기반이 forward range일 때 첫 일치 위치를 캐시할 수 있고, `take`를 덧붙여도 필터 반복자를 진행시키며 다음 일치 원소를 찾을 수 있다. 아래 실습에서는 조건자 호출 횟수 대신 값과 타입을 확인한다. [N4861 [range.filter.view]](https://timsong-cpp.github.io/cppwp/n4861/range.filter.view) · [N4861 [range.take]](https://timsong-cpp.github.io/cppwp/n4861/range.take)

## 심화 교재

### 임시 범위의 탐색 결과

`std::ranges::find`의 범위 오버로드는 `std::ranges::borrowed_iterator_t<R>`를 반환한다. 이름 있는 `readings`는 lvalue라 반복자가 반환된다. 임시 `std::vector<int>`에 적용한 식의 타입은 `std::ranges::dangling`이다. 예제의 `decltype`는 탐색을 실행하지 않고 결과 타입을 확인한다. `borrowed_range`는 범위 인자로부터 얻은 반복자가 그 범위 객체 자체의 수명에 묶이는지 판단하는 개념이다. 반복자가 가리키는 저장소의 수명을 연장하거나 반복자 무효화를 막아 주지는 않는다. [N4861 [range.range]](https://timsong-cpp.github.io/cppwp/n4861/range.range) · [N4861 [range.dangling]](https://timsong-cpp.github.io/cppwp/n4861/range.dangling)

### 원소 수정과 반복자 무효화

예제는 벡터를 재할당하지 않고 원소의 필드만 바꾼다. 같은 변환 뷰를 다시 읽어 새 값을 얻고, 필터는 바뀐 값에 따라 첫 일치 위치가 달라지는 실습에도 사용할 수 있도록 다시 구성한다. 벡터에 원소를 추가해 재할당이 일어나면 기존 반복자와 원소 참조가 무효화된다. 원본을 수정하는 코드에서는 이미 획득한 반복자와 캐시가 있는 뷰의 재사용 여부를 따로 판단한다. [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers)

## 실습 및 해설

실습마다 원본 사본에서 시작한다. 앞의 명령에서 소스 경로를 사본으로 바꾸어 빌드한다.

??? question "초급. 변환 결과가 필터 경계를 넘는 경우"
    `readings[1].value = 25;`를 `readings[1].value = 19;`로 바꾼다. 변경 뒤 두 뷰와 블록 바깥의 복사본을 비교한다.

    ??? success "해설"
        `view after: 20 38 66`, `selected after: 66`이다. `38`은 기준값 `40`보다 작다. 블록 바깥의 `snapshot`에는 `42 66`이 남는다.

??? question "중급. 처음 만난 결과만 저장하기"
    첫 `std::ranges::copy`에 전달하는 범위를 `selected | std::views::take(1)`로 바꾼다. 뒤쪽의 `selected_now`도 바꿔야 할까?

    ??? success "해설"
        복사할 범위만 제한했으므로 `snapshot before`와 `snapshot after source scope`는 모두 `42`만 출력한다. `selected_now`에는 기존과 같이 `50 66`이 나온다.

??? question "고급. 함수 결과를 소유하는 벡터로 반환하기"
    `main` 앞에 아래 함수를 추가하고 `main`의 마지막에 호출한다. 반환된 값을 읽는 시점에 어느 벡터가 살아 있는가?

    ```cpp
    std::vector<int> make_snapshot() {
        const std::vector<int> input{1, 2, 3};
        auto doubled = input | std::views::transform([](int value) {
            return value * 2;
        });
        std::vector<int> output;
        std::ranges::copy(doubled, std::back_inserter(output));
        return output;
    }
    ```

    ```cpp
    auto result = make_snapshot();
    print_values("returned:", result);
    ```

    ??? success "해설"
        `returned: 2 4 6`이 나온다. 함수 안의 `input`이 소멸한 뒤에도 호출자의 `result`는 복사된 원소를 소유한다. 함수에서 지역 벡터를 참조하는 `doubled`를 반환하면 참조 대상이 사라지므로 반환된 뷰를 순회할 수 없다.

## 확인 퀴즈

??? question "Q1. find의 프로젝션과 반환 반복자는 각각 무엇을 가리키는가?"
    ??? success "정답과 해설"
        프로젝션은 비교에 사용할 `Reading::value`를 얻고, 반환 반복자는 일치하는 `Reading` 원소를 가리킨다. 일치가 없으면 범위의 끝을 반환한다.

??? question "Q2. 원본이 21에서 25로 바뀌면 왜 기존 복사본에는 42가 남는가?"
    ??? success "정답과 해설"
        변환 뷰는 순회할 때 현재 원본을 읽는다. 복사본에는 바꾸기 전에 계산한 값이 저장되어 있다.

??? question "Q3. 임시 vector에 ranges::find를 호출하는 식의 타입은 무엇인가?"
    ??? success "정답과 해설"
        `std::ranges::dangling`이다. 알고리즘 호출 뒤 임시 벡터가 소멸할 수 있으므로 사용할 반복자를 돌려주지 않는다.

??? question "Q4. 벡터가 재할당된 후 앞서 얻은 반복자를 사용할 수 있는가?"
    ??? success "정답과 해설"
        재할당이 일어나면 기존 반복자는 무효화된다. 새 순회에 필요한 반복자를 다시 얻는다. 이 예제의 필드 수정은 재할당을 일으키지 않는다.

[26. 스레드](threads.md)에서는 작업자와 공유하는 객체의 수명 및 동기화를 다룬다. 이번 강의의 블록처럼 원본을 사용할 모든 작업이 끝나는 시점을 먼저 확인하는 것이 출발점이다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/cpp/language.html)
- [N4861 [alg.find] — ranges 탐색과 프로젝션](https://timsong-cpp.github.io/cppwp/n4861/alg.find)
- [N4861 [range.adaptors] — 뷰 어댑터](https://timsong-cpp.github.io/cppwp/n4861/range.adaptors)
- [N4861 [range.dangling] — 범위 알고리즘의 반환 타입](https://timsong-cpp.github.io/cppwp/n4861/range.dangling)
