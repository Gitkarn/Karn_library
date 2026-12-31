# 알고리즘 학습 경로

입력·출력 계약을 정하고, 작은 입력을 손으로 추적한 뒤 정당성과 비용을 설명한다. 01~08강을 공개했다. 09~20강은 집필 예정이다.

## 시작하기 전에

[자료구조 01강](../data-structures/abstract-data-types-and-complexity.md)에서 연산 비용부터 익힌다. 정렬 전에 [배열](../data-structures/arrays-and-amortized-analysis.md)을 복습한다. [이진 탐색 트리](../data-structures/binary-search-trees-and-balance.md)에서는 키 비교로 자식 한쪽을 고르는 방식을 볼 수 있고, [트라이](../data-structures/tries-and-prefixes.md)에서는 저장된 여러 단어가 공유하는 접두사를 경로로 나타낸다.

그래프 순회 전에 [스택](../data-structures/stacks-and-bracket-matching.md)과 [큐](../data-structures/queues-deques-and-ring-buffers.md)를 복습하고, [트리와 순회](../data-structures/trees-and-traversals.md)에서 깊이·너비 우선 방문 순서를 손으로 추적한다. [그래프의 인접 리스트와 행렬](../data-structures/graphs-adjacency-lists-and-matrices.md)에서 이웃을 읽는 비용을 확인한다. 최단 경로에서 우선순위가 필요한 경우 [힙과 우선순위 큐](../data-structures/heaps-and-priority-queues.md)를 먼저 본다. 최소 신장 트리에서 크루스칼 알고리즘을 읽기 전에 [서로소 집합과 합치기](../data-structures/disjoint-set-union.md)에서 간선을 추가할 때 연결 여부가 어떻게 달라지는지 확인한다.

누적 합과 차분 배열을 공부할 때 [구간 질의와 세그먼트 트리](../data-structures/segment-tree-range-sums.md)의 반열린 구간을 복습하고 값이 갱신되는 경우의 비용을 비교한다. 자료구조를 조합하고 경계를 검사하는 예로 [LRU 캐시 종합 실습](../data-structures/lru-cache.md)을 참고한다.

언어별 복습은 [Python 함수와 반환값](../python/functions.md), [C17 함수](../c/functions.md), [C++20 표준 알고리즘](../cpp/algorithms.md), [Rust 반복자](../rust-intermediate/iterators.md)에서 시작한다.

## 학습 경로

| 단계 | 강의 | 상태 | 완료 기준 |
|---|---|---|---|
| 분석과 탐색 | [01. 명세·불변식·경계 테스트](specifications-invariants-and-boundary-tests.md) | 공개 | 반복 불변식으로 종료 시점의 결과를 설명한다. |
| 분석과 탐색 | [02. 선형 탐색과 이진 탐색](linear-and-binary-search.md) | 공개 | 정렬 전제와 반열린 탐색 범위를 유지한다. |
| 분석과 탐색 | [03. 재귀·종료 조건·호출 스택](recursion-and-call-stack.md) | 공개 | 입력이 줄어드는 근거와 최대 호출 깊이를 설명한다. |
| 정렬과 배열 | [04. 삽입 정렬과 안정성](insertion-sort-and-stability.md) | 공개 | 중복 키의 원래 상대 순서를 확인한다. |
| 정렬과 배열 | [05. 병합 정렬과 분할 정복](merge-sort-and-divide-and-conquer.md) | 공개 | 병합 불변식과 보조 공간을 설명한다. |
| 정렬과 배열 | [06. 퀵 정렬과 분할](quick-sort-and-partitioning.md) | 공개 | 피벗과 중복 키가 재귀 깊이에 미치는 영향을 분석한다. |
| 정렬과 배열 | [07. 힙 정렬과 상위 K개](heap-sort-and-top-k.md) | 공개 | 전체 정렬과 크기 K 힙의 비용을 비교한다. |
| 정렬과 배열 | [08. 투 포인터와 슬라이딩 윈도](two-pointers-and-sliding-window.md) | 공개 | 포인터를 되돌리지 않아도 되는 전제를 찾는다. |
| 정렬과 배열 | 09. 누적 합과 차분 배열 | 집필 예정 | 빈 구간과 끝 경계에서 인덱스를 검증한다. |
| 설계 기법 | 10. 그리디와 교환 논증 | 집필 예정 | 지역 선택이 실패하는 반례를 구별한다. |
| 설계 기법 | 11. 백트래킹과 가지치기 | 집필 예정 | 선택을 되돌리고 가능한 해를 빠짐없이 열거한다. |
| 설계 기법 | 12. 동적 계획법 · 상태와 점화식 | 집필 예정 | 상태·기저값·계산 순서를 정한다. |
| 설계 기법 | 13. 동적 계획법 · 배낭과 수열 | 집필 예정 | 갱신 방향이 같은 항목의 재사용 여부를 어떻게 바꾸는지 확인한다. |
| 그래프 | 14. BFS·DFS | 집필 예정 | 방문 표시 시점과 미도달 정점을 검증한다. |
| 그래프 | 15. 위상 정렬과 순환 탐지 | 집필 예정 | 선행 관계를 만족하는 순서를 만들고 순환을 검출한다. |
| 그래프 | 16. 다익스트라와 음수 간선 | 집필 예정 | 비음수 전제와 음수 간선 반례를 설명한다. |
| 그래프 | 17. 벨만–포드와 음수 사이클 | 집필 예정 | 시작점에서 도달 가능한 음수 사이클을 판별한다. |
| 그래프 | 18. 최소 신장 트리 | 집필 예정 | 크루스칼로 사이클을 피하고 비연결 그래프를 구분한다. |
| 응용 | 19. 문자열 탐색과 KMP | 집필 예정 | 접두사 표로 비교를 재개하는 위치를 추적한다. |
| 응용 | 20. 종합 실습 · 경로 탐색기 | 집필 예정 | 입력 그래프 조건에 맞는 탐색을 골라 경로와 미도달 사례를 검증한다. |

공개 강의의 예제와 경계 검사를 실행하려면 저장소 루트에서 `python3 -I scripts/test_examples.py --track algorithms`를 실행한다.
