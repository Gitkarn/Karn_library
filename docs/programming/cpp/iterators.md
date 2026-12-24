# 21. 반복자

[20. STL 컨테이너](stl-containers.md)에서 알림을 수신 순서대로 `vector`에 저장했다. 이번에는 같은 목록에서 두 번째와 세 번째 알림을 먼저 확인하고, 이미 전달된 알림을 지워 대기 목록을 만든다.

## 학습 목표

- 반열린 구간 `[first, last)`의 원소와 빈 구간을 식별한다.
- 반복자 범주에 따라 가능한 이동과 거리 계산 비용을 설명한다.
- `erase`의 반환값을 받아 연속으로 삭제할 원소와 마지막 원소를 처리한다.
- 삭제나 추가 후 다시 얻어야 하는 반복자를 확인한다.

## 핵심 개념

### 시작은 포함하고 끝은 제외하기

`[first, last)`는 `first`부터 시작해 `++`로 `last`에 도달하기 직전까지의 구간이다. `last`는 원소를 가리킬 수도 있고 컨테이너의 끝을 나타내는 `end()`일 수도 있다. 어느 경우든 이 구간에서는 `last`를 읽지 않는다. `end()` 자체는 역참조할 수 없다. `first == last`이면 원소가 없는 구간이다. 예제에서 시작은 17번, 경계는 51번이다. 따라서 17번과 23번만 출력한다. 두 반복자는 같은 목록에서 구하고, 목록을 바꾸기 전에 구간 순회를 끝낸다. [N4861 [iterator.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/iterator.requirements.general)

### 이동 연산과 비용 확인하기

| 범주와 예 | 사용할 수 있는 이동 | `std::distance(first, last)` |
|---|---|---|
| 전방 반복자, `std::forward_list` | `++`, 여러 번 순회 가능 | 거리만큼 증가, O(D) |
| 양방향 반복자, `std::list` 및 `std::map` | `++`, 앞 원소가 있는 위치에서 `--` | 거리만큼 증가, O(D) |
| 임의 접근 반복자, `std::vector<Alert>`의 연속 반복자 | 위 이동과 `it + n`, `last - first` | 반복자 뺄셈, O(1) |

`D`는 순회하는 구간의 길이다. `std::next(first, 2)`는 이동한 사본을 반환한다. `list`에서는 두 번 증가하고 `vector`에서는 임의 접근을 사용한다. 예제의 `cbegin()`은 읽기 전용 원소 접근에 쓰는 반복자를 반환한다. 순회 상태인 반복자 변수 자체는 증가시킬 수 있다. [N4861 [iterator.operations]](https://timsong-cpp.github.io/cppwp/n4861/iterator.operations) · [N4861 [container.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/container.requirements.general) · [N4861 [forwardlist.overview]](https://timsong-cpp.github.io/cppwp/n4861/forwardlist.overview) · [N4861 [list.overview]](https://timsong-cpp.github.io/cppwp/n4861/list.overview) · [N4861 [associative.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/associative.reqmts)

### 삭제 뒤 반환된 반복자로 이어가기

`vector::erase(it)`는 지운 위치의 다음 원소를 가리키는 반복자를 돌려준다. 마지막 원소였다면 새로운 `end()`를 돌려준다. `it = alerts.erase(it);`로 이어갈 위치를 저장하고 삭제 분기에서는 증가시키지 않는다. 따라서 17번을 지운 직후 23번을 검사할 수 있다. 보존 분기에서만 `++it`을 실행한다. `vector`에서 삭제 위치부터 뒤의 반복자와 기존 `end()`는 무효화되므로 매번 현재 `alerts.end()`와 비교한다. [N4861 [sequence.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/sequence.reqmts) · [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers)

## 실행 예제

삭제 직전 검사 순서와 68번을 지운 직후의 반환 위치를 예측한다.

```cpp
--8<-- "examples/cpp/21.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/21.cpp -o /tmp/karn-cpp21
/tmp/karn-cpp21
```

예상 출력

```text
--8<-- "examples/cpp/expected/21.txt"
```

## 심화 교재

### 수정하기 전에 유효 범위 판단하기

| 연산 | 보관한 반복자의 유효성 |
|---|---|
| `vector::erase(it)` | 삭제 위치 앞은 유효하다. 그 위치부터 기존 `end()`까지 무효화된다. |
| `vector::push_back`, 재할당 없음 | 기존 원소의 반복자는 유효하다. 기존 `end()`는 무효화된다. |
| `vector::push_back`, 재할당 발생 | 기존 원소 반복자와 `end()`가 모두 무효화된다. |
| `list::erase(it)` | 지운 원소의 반복자만 무효화된다. |

무효화된 반복자는 역참조하거나 증가시키거나 순회 조건에 재사용하지 않는다. 삭제의 반환값이나 수정 뒤 컨테이너에서 새로 얻은 반복자를 사용한다. 예제에서 구간의 두 경계는 블록 안에서만 사용하고 삭제 뒤에는 보관하지 않는다. `vector::erase(first, last)`도 반열린 구간을 적용한다. 유효한 빈 구간 `[end(), end())`는 원소를 지우지 않는다. 단일 원소를 지우는 `erase(end())`에는 역참조 가능한 위치가 필요하므로 호출하면 안 된다. [N4861 [sequence.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/sequence.reqmts) · [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers) · [N4861 [list.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/list.modifiers)

### 안전한 루프의 비용 줄이기

`vector` 중간에서 원소를 하나 지우면 그 뒤 원소를 앞으로 옮기는 작업이 따른다. 매번 앞부분을 지우는 입력이면 이 루프는 전체 O(N²)까지 들 수 있다. 대기 목록을 한 번에 정리하려면 C++20의 `std::erase_if`를 쓸 수 있다. `vector`에 대한 이 함수는 남길 원소를 상대 순서대로 앞에 모은 뒤 뒤쪽 구간을 한 번에 지운다. 전체 작업량은 O(N)이다. `list`에 같은 반복 삭제 루프를 쓰면 한 번 순회하고 각 삭제가 O(1)이므로 전체 O(N)이다. [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers) · [N4861 [vector.erasure]](https://timsong-cpp.github.io/cppwp/n4861/vector.erasure) · [N4861 [alg.remove]](https://timsong-cpp.github.io/cppwp/n4861/alg.remove) · [N4861 [list.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/list.modifiers)

## 실습 및 해설

각 실습은 원본 예제의 새 사본에서 시작한다.

??? question "초급. 빈 구간 출력하기"
    1. `const auto last = std::next(first, 2);`를 `const auto last = first;`로 바꾼다.
    2. 구간의 길이와 삭제 후 대기 목록을 예측한 뒤 실행한다.

    ??? success "해설"
        첫 줄은 `window (0):`다. 반복문에 들어가지 않으므로 17번도 출력하지 않는다. 삭제 결과는 `removed: 3`, `pending: 42 51`이다.

??? question "중급. 같은 삭제 루프를 list에서 실행하기"
    1. `#include <vector>`를 `#include <list>`로, `std::vector<Alert>`를 `std::list<Alert>`로 바꾼다.
    2. 원본과 출력을 비교하고 `std::distance`가 두 컨테이너에서 거리를 구하는 방식을 설명한다.

    ??? success "해설"
        출력은 원본과 같다. `list`의 두 경계 간 거리는 반복자를 두 번 증가시켜 구한다. `vector`는 뺄셈을 사용한다. 두 컨테이너 모두 `erase`가 이어 갈 위치를 반환한다.

??? question "고급. 완료 알림을 한 번에 정리하기"
    1. `before` 선언과 바로 다음 삭제 루프를 아래 코드로 교체한다.
    2. `removed:` 출력에서 `before - alerts.size()`를 `removed`로 바꾸고 원본과 결과를 비교한다.

    ```cpp
    const auto removed = std::erase_if(alerts, [](const Alert& alert) {
        return alert.delivered;
    });
    ```

    ??? success "해설"
        삭제 수는 3이고 대기 순서는 42번, 51번이다. 연속해 있는 완료 알림과 맨 끝의 완료 알림까지 처리된다. `vector`에서 원소 하나씩 앞으로 밀어 당기는 삭제를 반복할 필요가 없다.

## 확인 퀴즈

??? question "Q1. last가 51번을 가리킬 때 51번도 구간에 들어가는가?"
    구간 표기에서 오른쪽 괄호의 의미를 떠올리자.

    ??? success "정답과 해설"
        `[first, last)`는 `last` 직전까지다. 51번은 경계이므로 포함되지 않는다.

??? question "Q2. list의 std::distance는 vector와 같은 방식으로 계산하는가?"
    두 반복자의 이동 연산을 확인하자.

    ??? success "정답과 해설"
        `list`는 첫 위치부터 증가하며 세고, `vector`는 반복자 차이를 구한다.

??? question "Q3. 17번을 erase한 직후 반환된 반복자는 어디를 가리키는가?"
    삭제 전 바로 다음 원소를 찾아보자.

    ??? success "정답과 해설"
        23번이다. 삭제 분기에서 반복자를 한 번 더 증가시키면 23번을 검사하지 못한다.

??? question "Q4. 마지막 원소를 지우면 루프는 어떻게 끝나는가?"
    반환값과 다음 반복 조건을 비교하자.

    ??? success "정답과 해설"
        반환값이 새 `end()`이므로 다음 조건이 거짓이다. 마지막 요소 뒤를 역참조하지 않는다.

??? question "Q5. vector가 재할당되지 않아도 오래된 end()가 무효화될 수 있는가?"
    끝에 추가하거나 중간에서 삭제했을 때 경계를 생각해 보자.

    ??? success "정답과 해설"
        그렇다. 끝에 추가하거나 원소를 지우면 기존 `end()`가 무효화된다. 수정 뒤 현재의 `end()`를 구한다.

[22. 알고리즘](algorithms.md)에서는 이 반열린 범위를 표준 알고리즘에 넘겨 작업 목록을 정렬하고, 검색과 삭제 뒤 반환되는 반복자를 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [iterator.requirements.general] — 반복자와 구간](https://timsong-cpp.github.io/cppwp/n4861/iterator.requirements.general)
- [N4861 [iterator.operations] — 반복자 이동과 거리](https://timsong-cpp.github.io/cppwp/n4861/iterator.operations)
- [N4861 [vector.erasure] — vector의 erase_if](https://timsong-cpp.github.io/cppwp/n4861/vector.erasure)
