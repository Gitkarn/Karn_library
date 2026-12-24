# 20. STL 컨테이너

알림 처리 도구에서 수신 순서대로 기록을 읽고, 채널별 건수를 이름순으로 보고하고, 번호로 알림의 채널을 찾는다. 같은 다섯 건에서 출발하지만 각 작업에 필요한 접근 방식이 다르다.

## 학습 목표

- 수신 순서, 키 정렬, 번호 조회라는 요구에 맞춰 컨테이너를 선택한다.
- 상수 시간, 분할 상환 상수 시간, 평균·최악 복잡도를 구분한다.
- 이미 가진 위치에서 지우는 비용과 그 위치를 찾는 비용을 따로 계산한다.

## 핵심 개념

### 필요한 연산부터 고르기

| 요구 | 컨테이너와 연산 | 복잡도 |
|---|---|---|
| 수신 순서 유지, 두 번째 알림 읽기 | `std::vector<Alert>`의 `at(1)` | 인덱스 접근 O(1), 끝에 한 건 추가는 분할 상환 O(1) |
| 채널명 순서로 건수 표시 | `std::map<std::string, int>`의 `operator[]`와 순회 | 한 키 접근 O(log K), 전체 순회 O(K) |
| 번호로 한 건 조회 | `std::unordered_map<int, std::string>`의 `find` | 평균 O(1), 최악 O(N) |
| 이미 위치를 아는 한 건을 중간에서 자주 삭제 | `std::list<Alert>`의 `erase(it)` | 삭제 O(1), 번호를 순회로 먼저 찾으면 최악 O(N) |

여기서 `N`은 알림 건수, `K`는 서로 다른 채널 수다. 복잡도는 각 컨테이너의 원소 수에 대한 것이며 문자열 비교나 해시 함수 한 번의 실제 시간도 입력과 구현에 따라 달라진다. [N4861 [sequence.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/sequence.reqmts) · [N4861 [vector.overview]](https://timsong-cpp.github.io/cppwp/n4861/vector.overview) · [N4861 [associative.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/associative.reqmts) · [N4861 [unord.req]](https://timsong-cpp.github.io/cppwp/n4861/unord.req) · [N4861 [list.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/list.modifiers)

### 집계와 조회의 차이

`++counts[alert.channel]`에서 처음 보는 채널의 값은 `0`으로 초기화된 뒤 증가한다. 두 번째부터는 기존 값을 증가시킨다. `map`의 기본 비교자로 문자열 키를 순회하면 예제에서는 `email`이 `sms`보다 먼저 나온다. 번호 색인에는 고유한 번호를 `emplace`로 한 번씩 넣는다. 조회는 `find`로 하고, 결과가 `end()`와 같으면 키가 없다는 뜻이므로 역참조하지 않는다. 이 조회는 키가 없어도 항목을 추가하지 않는다. [N4861 [map.access]](https://timsong-cpp.github.io/cppwp/n4861/map.access) · [N4861 [associative.reqmts]](https://timsong-cpp.github.io/cppwp/n4861/associative.reqmts) · [N4861 [unord.req]](https://timsong-cpp.github.io/cppwp/n4861/unord.req)

## 실행 예제

두 번째로 수신한 번호와 채널 집계의 첫 번째 줄을 예측한 뒤 실행한다.

```cpp
--8<-- "examples/cpp/20.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/20.cpp -o /tmp/karn-cpp20
/tmp/karn-cpp20
```

예상 출력

```text
--8<-- "examples/cpp/expected/20.txt"
```

## 심화 교재

### 한 번의 비용과 여러 번의 비용

`vector`의 용량이 부족해지면 끝에 한 건을 추가하는 호출도 기존 원소 수에 비례하는 작업을 할 수 있다. 분할 상환 O(1)은 끝 추가를 반복할 때 전체 비용을 추가 횟수로 나눈 분석이다. `unordered_map::find`의 평균 O(1)은 해시 조회의 평균 복잡도다. 충돌 등으로 한 조회가 O(N)까지 갈 수 있다. [N4861 [vector.overview]](https://timsong-cpp.github.io/cppwp/n4861/vector.overview) · [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers) · [N4861 [unord.req]](https://timsong-cpp.github.io/cppwp/n4861/unord.req)

### 순회 비용과 수정 후의 유효성

`vector<Alert>`의 원소는 연속 저장되므로 순차 접근에 유리할 수 있다. 일반적인 `list` 구현은 노드 사이를 따라간다. 실제 순회 시간은 원소 크기와 캐시 상태 등의 영향을 받는다. `vector`가 재할당하면 기존 원소의 반복자·포인터·참조와 기존 `end()`가 모두 무효화된다. `list`에서 원소 하나를 지우면 그 원소를 가리키던 반복자·참조가 무효화된다. 번호 색인에서 재해시가 일어나면 `unordered_map`의 기존 반복자가 무효화되지만 원소에 대한 포인터와 참조의 유효성은 유지된다. [N4861 [vector.overview]](https://timsong-cpp.github.io/cppwp/n4861/vector.overview) · [N4861 [vector.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers) · [N4861 [list.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/list.modifiers) · [N4861 [unord.req]](https://timsong-cpp.github.io/cppwp/n4861/unord.req)

## 실습 및 해설

각 실습은 원본 예제의 새 사본에서 시작한다.

??? question "초급. 없는 번호 조회하기"
    1. `channels_by_id.find(23)`을 `channels_by_id.find(99)`로 바꾼다.
    2. 조회 뒤 색인 크기를 `std::cout << "indexed: " << channels_by_id.size() << '\n';`로 출력하고 확인한다.

    ??? success "해설"
        마지막 두 줄은 `id missing`, `indexed: 5`다. 없는 키를 `find`로 조회해도 색인이 커지지 않는다.

??? question "중급. 수신 순서와 보고 순서 비교하기"
    1. `alerts` 초기화 목록의 첫 두 줄을 맞바꾼다.
    2. 수신, 집계, 조회 출력 중 바뀔 줄을 예측하고 확인한다.

    ??? success "해설"
        첫 줄만 `second arrival: 42`로 바뀐다. 채널별 건수와 `map`의 키 순서, 고유 번호 23의 채널은 그대로다.

??? question "고급. 정렬 요구가 있는 집계에 해시 컨테이너 쓰기"
    1. `counts`의 타입을 `std::unordered_map<std::string, int>`로 바꾼다.
    2. 집계 출력의 범위 기반 루프 대신 아래 코드로 보고 순서를 지정한다.

    ```cpp
    const char* const channels[] = {"email", "sms"};
    for (const char* channel : channels) {
        std::cout << channel << ": " << counts.at(channel) << '\n';
    }
    ```

    ??? success "해설"
        이 입력의 보고 순서는 원본과 같다. 해시 컨테이너의 순회 순서에는 키 정렬 보장이 없으므로 순서를 출력 코드가 지정했다. `at`으로 읽는 두 키는 이 입력에 모두 있다. 채널 집합도 입력에 따라 바뀐다면 모든 키를 모아 정렬하거나 원래의 `map`을 사용한다.

## 확인 퀴즈

??? question "Q1. 두 번째 수신 알림을 읽으려면 왜 vector가 편한가?"
    수신 순서와 위치 접근을 생각해 보자.

    ??? success "정답과 해설"
        뒤에 추가한 순서가 유지되고, 인덱스로 O(1)에 읽을 수 있다.

??? question "Q2. unordered_map의 find는 항상 O(1)인가?"
    충돌이 많은 경우를 생각해 보자.

    ??? success "정답과 해설"
        평균은 O(1), 최악은 O(N)이다.

??? question "Q3. list를 고르면 번호로 찾아 지우는 전체 작업도 O(1)인가?"
    찾기와 삭제를 나누어 보자.

    ??? success "정답과 해설"
        삭제 위치를 이미 알면 한 건의 삭제는 O(1)이다. 처음부터 번호를 훑어 찾으면 탐색에는 최악 O(N)이 든다.

??? question "Q4. map 없이 채널명 순서로 출력하려면 무엇이 필요한가?"
    컨테이너의 순회 순서와 보고 순서를 구분하자.

    ??? success "정답과 해설"
        별도로 출력 순서를 지정하거나 키를 모아 정렬해야 한다.

??? question "Q5. vector 끝에 한 건 추가할 때도 기존 반복자를 잃을 수 있는가?"
    기존 용량을 초과하는 경우를 생각해 보자.

    ??? success "정답과 해설"
        재할당이 일어나면 원소 반복자와 기존 `end()`가 모두 무효화된다. 재할당이 없는 끝 추가에서도 기존 `end()`는 무효화된다.

[21. 반복자](iterators.md)에서는 이 수신 목록에서 전달 완료된 알림을 지우고, 삭제 뒤 순회를 이어갈 위치를 구한다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [vector.modifiers] — 벡터 수정과 반복자 무효화](https://timsong-cpp.github.io/cppwp/n4861/vector.modifiers)
- [N4861 [list.modifiers] — 리스트 삽입과 삭제](https://timsong-cpp.github.io/cppwp/n4861/list.modifiers)
- [N4861 [unord.req] — 해시 연관 컨테이너](https://timsong-cpp.github.io/cppwp/n4861/unord.req)
