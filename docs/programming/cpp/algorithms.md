# 22. 알고리즘

[21강 반복자](iterators.md)에서 배운 반열린 범위로 작업 목록을 정렬하고, 원하는 작업을 찾아 낮은 우선순위 값을 가진 작업을 지운다. 작업 목록은 `std::vector<Task>`에 두고, 어떤 작업을 앞에 둘지와 어떤 작업을 골라낼지는 일반 함수로 전달한다.

## 학습 목표

- 반복자 쌍 `[first, last)`로 전체 또는 일부 범위를 지정한다.
- 엄격 약순서를 만족하는 비교 함수를 작성하고 동률의 입력 순서를 유지한다.
- `find_if`의 반환값에서 검색 성공과 실패를 구분한다.
- `remove_if`와 `vector::erase`가 각각 무엇을 바꾸는지 출력으로 확인한다.

## 핵심 개념

### 범위와 조건

`[first, last)`는 `first`에서 시작해 `last` 직전에 끝나는 반열린 범위다. 두 반복자가 같으면 빈 범위다. `tasks.begin(), tasks.end()`는 목록 전체를 가리킨다. `tasks.cbegin(), tasks.cend()`의 반복자로는 원소를 읽을 수 있다. 두 반복자는 같은 컨테이너에서 얻고, 끝 반복자는 역참조하지 않는다.

`std::stable_sort`의 비교 함수는 인자 두 개를 받아 왼쪽을 오른쪽보다 앞에 둘지를 답한다. `find_if`와 `remove_if`의 조건 함수(predicate)는 인자 하나를 받아 각각 찾을지, 제거할지를 답한다. 표준 알고리즘은 반복자를 따라 이동하고 각 작업의 기준은 이 함수들이 정한다.

### 비교 함수와 동률

`by_priority(a, b)`는 `a.priority < b.priority`일 때만 참이다. 비교에 필요한 엄격 약순서(strict weak ordering)에서는 자기 자신보다 앞서는 원소가 없고, 앞선다는 관계에 추이성이 있어야 한다. 두 방향 모두 거짓이면 두 원소는 비교상 동등하다. 이 동등 관계도 추이적이어야 한다. 우선순위가 같은 A와 C는 이 기준에서 동등하므로 `stable_sort`가 입력 순서 A, C를 보존한다. `std::sort`는 동률의 입력 순서를 보장하지 않는다.

`<=`를 쓰면 A를 자기 자신과 비교할 때 참이 된다. 값이 같은 A와 C도 양방향으로 서로 앞선다고 답한다. 이 함수는 정렬의 요구 조건을 위반하므로, 실제 정렬에 넘기기 전에 비교 함수만 호출해 확인한다.

### 반환값으로 다음 작업 고르기

| 호출 | 반환값 | 이 예제에서 하는 일 |
| --- | --- | --- |
| `std::stable_sort(first, last, by_priority)` | `void` | 목록의 순서를 제자리에서 바꾼다. |
| `std::find_if(first, last, priority_two)` | 처음 참이 된 위치 또는 `last` | 끝 위치인지 확인한 뒤 작업 ID를 읽는다. |
| `std::remove_if(first, last, below_two)` | 남길 구간의 끝 `kept_end` | 남길 원소를 기존 순서대로 앞쪽에 모은다. |
| `tasks.erase(kept_end, tasks.end())` | 삭제 구간의 다음 위치. 여기서는 새 `end()` | 뒤쪽 구간의 원소를 지워 벡터 크기를 줄인다. |

`remove_if` 직후에도 벡터에 원소 네 개가 있다. 남길 구간 `[begin(), kept_end)`에만 원하는 값이 순서대로 들어 있다. 꼬리에는 이동된 원소가 있을 수 있으므로 그 값을 해석하는 대신 `erase`에 범위로 넘긴다. 삭제 지점부터 뒤의 반복자와 참조는 무효화된다. 이후 끝 위치가 필요하면 새로 얻는다.

## 실행 예제

정렬 직후의 ID 순서와 검색 결과를 적고, `remove_if` 직후의 벡터 크기와 남길 원소 수를 각각 예측한다.

```cpp
--8<-- "examples/cpp/22.cpp"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/22.cpp -o "$lab_dir/algorithms"
"$lab_dir/algorithms"
```

```text
--8<-- "examples/cpp/expected/22.txt"
```

## 시스템 및 CPU 관점

벡터의 원소는 연속 저장된다. `find_if`는 앞에서부터 검사하며 최악의 경우 범위 전체를 확인한다. `remove_if`는 조건을 검사하면서 남길 원소를 앞쪽으로 옮길 수 있다. 따라서 조건 계산 비용과 원소를 이동하는 비용을 따로 생각할 수 있다. 이 예제의 `Task`는 작은 값 타입이지만, 원소 타입이나 데이터가 달라지면 같은 호출도 비용이 달라진다.

## 심화 교재

`stable_sort`는 필요한 추가 메모리를 사용할 수 있으면 비교 횟수가 `O(N log N)`, 추가 메모리를 충분히 확보하지 못하면 `O(N log² N)` 이하다. 여기서 `N`은 선택한 범위의 길이다. C++20 표준은 안정성과 비교 횟수의 상한을 규정한다. 구체적인 정렬 구현과 실행 시간은 라이브러리, 비교 함수, 데이터에 따라 달라진다. [N4861 [stable.sort]](https://timsong-cpp.github.io/cppwp/n4861/stable.sort)

## 실습 및 해설

각 실습은 원본을 별도로 복사해 시작한다. 위의 엄격 빌드에서 입력 파일을 방금 편집한 사본으로 바꿔 실행한다.

??? question "초급. 정렬할 범위 줄이기"
    `cp examples/cpp/22.cpp "$lab_dir/part.cpp"`로 사본을 만든다. 정렬 호출의 `tasks.end()`만 `tasks.begin() + 1`로 바꾼다. 검색과 삭제는 전체 목록에 적용한다. 정렬 직후와 삭제 직후 ID 순서를 적는다.

    ??? success "해설"
        정렬 범위에는 A 하나만 들어 있으므로 `sorted: A=2 B=1 C=2 D=3`이다. `remove_if`는 전체 목록에서 B를 골라내고 남긴 원소의 상대 순서를 보존한다. `erase` 뒤에는 `A C D`가 남는다.

??? question "중급. 검색의 실패 처리 확인하기"
    `cp examples/cpp/22.cpp "$lab_dir/search.cpp"`로 사본을 만든다. 두 번째 검색에서 `priority_four` 대신 `priority_two`를 넘긴다. 출력 라벨도 `second search reaches end: `로 바꿔 결과를 확인한다.

    ??? success "해설"
        `second search reaches end: false`가 나온다. 첫 번째와 두 번째 검색 모두 A를 가리킨다. `find_if`는 조건을 만족한 첫 위치에서 멈추며, C도 조건에 맞지만 A 뒤에 있다.

??? question "고급. 비교 함수의 전제 검사하기"
    `cp examples/cpp/22.cpp "$lab_dir/compare.cpp"`로 사본을 만든다. `main`에서 벡터 선언 다음에 아래 두 줄을 넣고, 이어지던 정렬 호출부터 마지막 닫는 중괄호 직전까지 지운다. 자기 자신을 비교했을 때 두 식의 결과를 예측한다.

    ```cpp
    std::cout << std::boolalpha << by_priority(tasks[0], tasks[0]) << '\n';
    std::cout << (tasks[0].priority <= tasks[0].priority) << '\n';
    ```

    ??? success "해설"
        `false`, `true`가 차례로 나온다. `<=`는 엄격 약순서가 요구하는 비반사성을 위반한다. 실제 정렬 알고리즘에는 `by_priority`처럼 요구 조건을 지키는 비교 함수만 전달한다.

## 확인 퀴즈

??? question "Q1. [begin(), begin() + 1)에는 무엇이 들어가는가?"
    ??? success "정답과 해설"
        첫 원소 하나가 들어간다. 끝 반복자가 가리키는 두 번째 원소는 범위에서 제외한다.

??? question "Q2. A와 C의 동률에서 A가 앞서는 근거는 무엇인가?"
    ??? success "정답과 해설"
        우선순위가 같아서 비교 결과가 두 방향 모두 거짓이다. `stable_sort`가 비교상 동등한 원소의 입력 순서를 보존한다.

??? question "Q3. priority_four 검색의 결과를 역참조할 수 있는가?"
    ??? success "정답과 해설"
        결과는 검색에 넘긴 `cend()`다. 가리키는 원소가 없으므로 먼저 `cend()`와 비교한다.

??? question "Q4. remove_if의 반환값은 지워진 원소의 수인가?"
    ??? success "정답과 해설"
        남길 구간 바로 뒤의 반복자다. 이 예제에서 시작부터 반환값까지 거리는 3이고, 벡터의 크기는 `erase` 전까지 4다.

??? question "Q5. 숫자 우선순위를 내림차순으로 비교하려면 어떤 연산을 쓰는가?"
    ??? success "정답과 해설"
        `left.priority > right.priority`를 쓴다. 같은 값에서는 거짓이므로 동률은 그대로 유지된다.

[23강 람다](lambdas.md)에서는 같은 목록과 알고리즘을 사용하면서 호출 자리에서 조건을 만들고, 실행 중에 정한 검색 기준을 보관한다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [alg.sorting] — 비교 함수 요구 조건](https://timsong-cpp.github.io/cppwp/n4861/alg.sorting)
- [N4861 [alg.find] — 검색의 반환값](https://timsong-cpp.github.io/cppwp/n4861/alg.find)
- [N4861 [alg.remove] — 남길 구간과 순서](https://timsong-cpp.github.io/cppwp/n4861/alg.remove)
- [N4861 [vector.modifiers] — 삭제와 반복자 무효화](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers)
