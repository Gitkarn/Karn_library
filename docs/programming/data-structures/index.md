# 자료구조 학습 경로

필요한 연산과 경계 조건을 먼저 적고, 그 계약을 만족하는 저장 방식을 선택한다. 실행 예제는 Python 표준 라이브러리만 사용한다. C17·C++20·Rust 비교는 해당 언어를 이미 공부한 독자가 같은 설계를 옮겨 볼 때 읽는다.

## 시작하기 전에

- [Python 입문](../python/index.md)의 반복문·리스트·함수를 먼저 익힌다. 노드 클래스를 읽기 어렵다면 [Python 중급](../python-intermediate/index.md)의 객체 지향 부분을 복습한다.
- 구현을 비교할 때 [C17](../c/index.md)의 배열·포인터·동적 메모리, [C++20](../cpp/index.md)의 컨테이너와 RAII, [Rust](../rust/index.md)의 소유권·빌림·컬렉션을 함께 본다.
- 탐색과 정렬을 더 공부하려면 [알고리즘 학습 경로](../algorithms/index.md)의 [01강 명세·불변식·경계 테스트](../algorithms/specifications-invariants-and-boundary-tests.md)로 이어 간다.

## 학습 경로

| 단계 | 강의 | 상태 | 완료 기준 |
|---|---|---|---|
| 표현과 선형 구조 | [01. 추상 자료형과 연산 비용·복잡도](abstract-data-types-and-complexity.md) | 공개 | 입력 크기와 기준 연산을 정의하고 최선·최악 비용을 설명한다. |
| 표현과 선형 구조 | [02. 배열·동적 배열과 분할 상환](arrays-and-amortized-analysis.md) | 공개 | 길이·용량·이동 횟수를 표로 추적한다. |
| 표현과 선형 구조 | [03. 연결 리스트와 경계](linked-lists-and-boundaries.md) | 공개 | 빈 리스트와 마지막 노드 삭제 뒤의 불변식을 확인한다. |
| 표현과 선형 구조 | [04. 스택과 괄호 검사](stacks-and-bracket-matching.md) | 공개 | 닫는 괄호를 만날 때 유지할 불변식을 세운다. |
| 표현과 선형 구조 | [05. 큐·덱과 원형 버퍼](queues-deques-and-ring-buffers.md) | 공개 | 인덱스가 순환할 때 빈 상태와 포화를 구분한다. |
| 조회와 우선순위 | [06. 해시 테이블·충돌·부하율](hash-tables-and-load-factor.md) | 공개 | 충돌 해결과 재해싱의 비용을 비교한다. |
| 조회와 우선순위 | [07. 집합·맵과 키 계약](sets-maps-and-key-contracts.md) | 공개 | 동등성·해시·순서 요구에 따라 컨테이너를 고른다. |
| 조회와 우선순위 | [08. 힙과 우선순위 큐](heaps-and-priority-queues.md) | 공개 | 삽입·최솟값 삭제 뒤 힙 불변식을 복구하고 동률을 처리한다. |
| 계층과 관계 | [09. 트리와 순회](trees-and-traversals.md) | 공개 | 전위·중위·후위·레벨 순회를 손으로 추적한다. |
| 계층과 관계 | [10. 이진 탐색 트리와 균형](binary-search-trees-and-balance.md) | 공개 | 높이와 연산 비용의 관계를 설명한다. |
| 계층과 관계 | [11. 트라이와 접두사](tries-and-prefixes.md) | 공개 | 단어 끝과 접두사 경로를 구별한다. |
| 계층과 관계 | [12. 그래프의 인접 리스트와 행렬](graphs-adjacency-lists-and-matrices.md) | 공개 | 희소·밀집 그래프의 메모리와 조회 비용을 비교한다. |
| 응용과 설계 | [13. 서로소 집합과 합치기](disjoint-set-union.md) | 공개 | 경로 압축과 크기별 합치기로 연결 여부를 검사한다. |
| 응용과 설계 | [14. 구간 질의와 세그먼트 트리](segment-tree-range-sums.md) | 공개 | 반열린 구간의 합과 점 갱신을 검증한다. |
| 응용과 설계 | [15. 종합 실습 · LRU 캐시](lru-cache.md) | 공개 | 해시 맵과 이중 연결 리스트를 결합하고 용량 0·1을 시험한다. |

공개된 강의의 예제를 검사하려면 저장소 루트에서 `python3 -I scripts/test_examples.py --track data-structures`를 실행한다.
