# Karn Library

**프로그래밍 강의 모음 · 문서 버전 v0.7.5**

Python, Rust, C, C++와 자료구조, 알고리즘, 데이터 사이언스를 한국어로 다룬다. 강의에 포함된 예제 파일은 CI가 컴파일하거나 실행하고, 출력이 정해진 예제는 출력까지 검사한다.

<div class="grid cards" markdown>

- **Python 입문 · 8강**

    프로그래밍이 처음인 독자를 위한 입문. 값에서 파일까지.

    [Python 입문 시작](programming/python/index.md)

- **Python 중급 · 15강 공개**

    객체와 함수 설계, 지연 처리, 자원 정리와 예외 복구를 익혀 문서 검사 CLI를 만들고 테스트한다.

    [Python 중급 시작](programming/python-intermediate/index.md) · [15강 문서 검사 CLI](programming/python-intermediate/document-check-cli.md)

- **Python 심화 · 10강 공개**

    객체 모델, 동시 검사 작업의 취소·종료, 시간·할당 측정을 익히고 동시 문서 검사기를 완성한다.

    [Python 심화 학습 경로](programming/python-advanced/index.md) · [01강 속성 탐색과 Descriptor](programming/python-advanced/attribute-lookup-and-descriptors.md) · [05강 TaskGroup·취소·시간 제한](programming/python-advanced/task-groups-and-cancellation.md) · [09강 메모리 측정](programming/python-advanced/memory-measurement.md) · [10강 동시 문서 검사기](programming/python-advanced/concurrent-document-checker.md)

- **자료구조 · 15강 전체 공개**

    선형 자료구조의 경계와 조회 비용을 익히고, 트리 순회·탐색과 그래프 표현을 비교한다. Python으로 서로소 집합과 세그먼트 트리를 구현하고, 해시 맵과 연결 리스트를 결합해 LRU 캐시를 완성한다.

    [자료구조 학습 경로](programming/data-structures/index.md) · [01강 추상 자료형과 연산 비용](programming/data-structures/abstract-data-types-and-complexity.md) · [09강 트리와 순회](programming/data-structures/trees-and-traversals.md) · [12강 그래프의 인접 리스트와 행렬](programming/data-structures/graphs-adjacency-lists-and-matrices.md)

- **알고리즘 · 01~08강 공개**

    입력과 출력의 계약을 정하고, 선형·이진 탐색과 재귀를 손으로 추적한다. 삽입·병합·퀵·힙 정렬을 비교하고, 상위 K개와 연속 구간을 찾는 조건을 검증한다.

    [알고리즘 학습 경로](programming/algorithms/index.md) · [01강 명세·불변식·경계 테스트](programming/algorithms/specifications-invariants-and-boundary-tests.md) · [05강 병합 정렬과 분할 정복](programming/algorithms/merge-sort-and-divide-and-conquer.md) · [08강 투 포인터와 슬라이딩 윈도](programming/algorithms/two-pointers-and-sliding-window.md)

- **데이터 사이언스 입문 · 25강**

    NumPy, pandas, 통계와 수학, 머신러닝 입문. Python 입문을 먼저 읽는다.

    [데이터 사이언스 입문 시작](programming/data-science/index.md)

- **Rust 입문 · 10강**

    소유권과 빌림, 오류 처리, 모듈과 테스트. 독립 과정.

    [Rust 입문 시작](programming/rust/index.md)

- **Rust 중급 · 15강 공개**

    [준비 실습](programming/rust-intermediate/preparation.md) → [01강 소유권·이동 심화](programming/rust-intermediate/ownership-and-partial-moves.md) → [02강 참조·라이프타임](programming/rust-intermediate/references-and-lifetimes.md) → [03강 제네릭](programming/rust-intermediate/generics.md) → [04강 Trait·다형성](programming/rust-intermediate/traits-and-polymorphism.md) → [05강 Trait Bound·where](programming/rust-intermediate/trait-bounds-and-where.md) → [06강 패턴 매칭](programming/rust-intermediate/pattern-matching.md) → [07강 클로저](programming/rust-intermediate/closures.md) → [08강 Iterator](programming/rust-intermediate/iterators.md) → [09강 컬렉션 성능](programming/rust-intermediate/collection-performance.md) → [10강 문자열 UTF-8](programming/rust-intermediate/strings-and-utf8.md) → [11강 사용자 정의 오류](programming/rust-intermediate/custom-errors.md) → [12강 Box](programming/rust-intermediate/box.md) → [13강 Rc·RefCell](programming/rust-intermediate/rc-and-refcell.md) → [14강 테스트·문서화](programming/rust-intermediate/testing-and-documentation.md) → [15강 CLI 종합 프로젝트](programming/rust-intermediate/word-frequency-cli.md)

    [Rust 중급 학습 순서](programming/rust-intermediate/index.md)

- **Rust 심화 · 01~15강 공개**

    [01강 메모리 배치·정렬](programming/rust-advanced/memory-layout-and-alignment.md) → [02강 Drop과 자원 관리](programming/rust-advanced/drop-and-resource-management.md) → [03강 Cell·RefCell 내부 가변성](programming/rust-advanced/cell-and-refcell.md) → [04강 Send·Sync](programming/rust-advanced/send-and-sync.md)

    [05강 스레드 spawn·scope·join](programming/rust-advanced/threads.md) → [06강 Arc·Mutex로 공유 상태 다루기](programming/rust-advanced/arc-and-mutex.md) → [07강 mpsc 채널의 송신과 수신 종료](programming/rust-advanced/mpsc-channels.md) → [08강 Atomic 카운터와 메모리 순서](programming/rust-advanced/atomics-and-ordering.md)

    [09강 async·await와 지연 실행](programming/rust-advanced/async-and-await.md) → [10강 Future·Pin·Waker와 실행기](programming/rust-advanced/future-pin-and-waker.md) → [11강 macro_rules! 위생과 평가 횟수](programming/rust-advanced/macro-rules.md) → [12강 unsafe 안전 계약과 안전한 API 경계](programming/rust-advanced/unsafe-contracts.md)

    [13강 C FFI와 안전한 래퍼](programming/rust-advanced/c-ffi.md) → [14강 결과를 유지하는 최적화와 측정](programming/rust-advanced/optimization.md) → [15강 병렬 파일 분석기](programming/rust-advanced/parallel-file-analyzer.md)

    [Rust 심화 학습 순서](programming/rust-advanced/index.md)

- **C · C17 · 28강**

    입문 → 언어 심화 → 메모리·저수준 → 성능.

    [C 학습 순서](programming/c/index.md)

- **C++ · C++20 · 38강**

    입문 → 핵심 언어 → 객체·자원 → 템플릿·표준 라이브러리 → 동시성·성능.

    [C++ 학습 순서](programming/cpp/index.md)

</div>

## 학습 및 검증

[엔지니어링 워크플로](engineering-workflow.md)에서 기술 다이어그램과 로컬 테스트 방법을 확인한다.

[로드맵](roadmap.md)

## C/C++ 심화 시리즈

각 언어의 1단계 입문(00~07강)을 마치면 2단계 01강으로 이어진다. C++의 2단계 01~30강은 심화 콘텐츠를 제공한다. [C 개요](programming/c/index.md)와 [C++ 개요](programming/cpp/index.md)에서 강의별 난이도와 선수 지식, 과목 간 연결을 확인한다.
