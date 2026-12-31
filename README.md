# Karn Library

한국어로 쓴 공개 프로그래밍 강의 저장소. [사이트](https://gitkarn.github.io/Karn_library/)

문서 버전은 v0.7.5이다. 문서 버전은 이 저장소의 강의 편집본을 가리킨다. 사이트의 저장소 배지는 GitHub에서 확인한 최신 정식 릴리스 버전을 표시한다.

## 강의 목차

| 트랙 | 강의 | 비고 |
|---|---|---|
| [Python 입문](docs/programming/python/index.md) | 8강 | 프로그래밍이 처음인 독자를 위한 과정 |
| [Python 중급](docs/programming/python-intermediate/index.md) | 15강 공개 | 객체·함수 설계부터 문서 검사 CLI까지 |
| [Python 심화](docs/programming/python-advanced/index.md) | 10강 공개 | 객체 모델·비동기·성능과 동시 문서 검사기 |
| [자료구조](docs/programming/data-structures/index.md) | 15강 전체 공개 | 선형 구조, 해시·집합·맵·힙, 트리·그래프, 서로소 집합, 세그먼트 트리, LRU 캐시 |
| [알고리즘](docs/programming/algorithms/index.md) | 01~08강 공개 · 09~20강 집필 예정 | 명세·불변식, 탐색, 재귀, 삽입·병합·퀵·힙 정렬, 상위 K개, 투 포인터·슬라이딩 윈도 |
| [데이터 사이언스 입문](docs/programming/data-science/index.md) | 25강 | NumPy·pandas·통계·수학·머신러닝 입문 |
| [Rust 입문](docs/programming/rust/index.md) | 10강 | 00~09강 |
| [Rust 중급](docs/programming/rust-intermediate/index.md) | 15강 공개 | [준비 실습](docs/programming/rust-intermediate/preparation.md) → [01강 소유권·이동 심화](docs/programming/rust-intermediate/ownership-and-partial-moves.md) → [02강 참조·라이프타임](docs/programming/rust-intermediate/references-and-lifetimes.md) → [03강 제네릭](docs/programming/rust-intermediate/generics.md) → [04강 Trait·다형성](docs/programming/rust-intermediate/traits-and-polymorphism.md) → [05강 Trait Bound·where](docs/programming/rust-intermediate/trait-bounds-and-where.md) → [06강 패턴 매칭](docs/programming/rust-intermediate/pattern-matching.md) → [07강 클로저](docs/programming/rust-intermediate/closures.md) → [08강 Iterator](docs/programming/rust-intermediate/iterators.md) → [09강 컬렉션 성능](docs/programming/rust-intermediate/collection-performance.md) → [10강 문자열 UTF-8](docs/programming/rust-intermediate/strings-and-utf8.md) → [11강 사용자 정의 오류](docs/programming/rust-intermediate/custom-errors.md) → [12강 Box](docs/programming/rust-intermediate/box.md) → [13강 Rc·RefCell](docs/programming/rust-intermediate/rc-and-refcell.md) → [14강 테스트·문서화](docs/programming/rust-intermediate/testing-and-documentation.md) → [15강 CLI 종합 프로젝트](docs/programming/rust-intermediate/word-frequency-cli.md) |
| [Rust 심화](docs/programming/rust-advanced/index.md) | 15강 공개 | [01강 메모리 배치·정렬](docs/programming/rust-advanced/memory-layout-and-alignment.md) → [02강 Drop과 자원 관리](docs/programming/rust-advanced/drop-and-resource-management.md) → [03강 Cell·RefCell 내부 가변성](docs/programming/rust-advanced/cell-and-refcell.md) → [04강 Send·Sync](docs/programming/rust-advanced/send-and-sync.md) → [05강 스레드 spawn·scope·join](docs/programming/rust-advanced/threads.md) → [06강 Arc·Mutex로 공유 상태 다루기](docs/programming/rust-advanced/arc-and-mutex.md) → [07강 mpsc 채널의 송신과 수신 종료](docs/programming/rust-advanced/mpsc-channels.md) → [08강 Atomic 카운터와 메모리 순서](docs/programming/rust-advanced/atomics-and-ordering.md) → [09강 async·await와 지연 실행](docs/programming/rust-advanced/async-and-await.md) → [10강 Future·Pin·Waker와 실행기](docs/programming/rust-advanced/future-pin-and-waker.md) → [11강 macro_rules! 위생과 평가 횟수](docs/programming/rust-advanced/macro-rules.md) → [12강 unsafe 안전 계약과 안전한 API 경계](docs/programming/rust-advanced/unsafe-contracts.md) → [13강 C FFI와 안전한 래퍼](docs/programming/rust-advanced/c-ffi.md) → [14강 결과를 유지하는 최적화와 측정](docs/programming/rust-advanced/optimization.md) → [15강 병렬 파일 분석기](docs/programming/rust-advanced/parallel-file-analyzer.md) |
| [C17 강의](docs/programming/c/index.md) | 28강 | 입문 8강과 후속 20강 |
| [C++20 강의](docs/programming/cpp/index.md) | 38강 | 입문 8강과 후속 30강(01~30강 심화) |

C·C++ 개요에서 강의별 난이도와 선수 지식, 과목 간 연결을 확인할 수 있다. Rust 입문 09강 다음에는 준비 실습에서 소유권·빌림, 오류 처리, 모듈·테스트를 복습한다.

실습 형식은 트랙마다 다르다. Python·자료구조·데이터 사이언스 강의의 직접 해 보기와 퀴즈 확인 코드는 `.py`, Rust 강의는 `.rs`, C 입문은 `.c`, C++ 입문은 `.cpp` 파일이다. C·C++의 2단계 이후 강의는 본문의 "실습 및 해설" 절에 문제와 해설을 둔다. 어느 트랙에서도 Jupyter 노트북(`.ipynb`)은 쓰지 않는다.

## 로컬 빌드와 검증

Ubuntu/WSL GCC 환경 기준이다. 자세한 내용은 [엔지니어링 워크플로](docs/engineering-workflow.md)를 참고한다.

```bash
pip install -r requirements.txt -r requirements-data.txt
python scripts/test_examples.py
python scripts/test_examples.py --sanitize
python scripts/lint_lessons.py
mkdocs build --strict
python scripts/check_quiz_html.py
mkdocs serve
```

Rust 예제를 검증하려면 `rustc` 1.85 이상(에디션 2024)이 필요하다. 없으면 `test_examples.py`가 실패하며, Rust 없이 나머지만 확인할 때는 `--track python`처럼 트랙을 지정한다(`--track`은 반복할 수 있다).

자료구조 예제만 확인하려면 `python scripts/test_examples.py --track data-structures`를, 알고리즘 예제만 확인하려면 `python scripts/test_examples.py --track algorithms`를 실행한다.

Rust 입문·중급·심화 예제만 확인하려면 `python scripts/test_examples.py --track rust --track rust-intermediate --track rust-advanced`를 실행한다. 중급 Cargo 프로젝트는 아래 명령으로 검증한다.

```bash
(
  for project in prepare testing-and-documentation word-frequency-cli; do
    cargo test --locked --manifest-path "examples/rust-intermediate/$project/Cargo.toml" || exit 1
  done
)
```

데이터 사이언스 트랙의 NumPy·pandas·scikit-learn 예제는 위 명령의 `requirements-data.txt`로 고정한 버전이 설치되어 있어야 하며, 없거나 다르면 `test_examples.py`가 실패한다. 사이트만 빌드할 때는 `requirements.txt`만 설치해도 되고, NumPy·pandas·scikit-learn 없이 다른 트랙의 예제만 확인할 때도 `--track python`처럼 지정한다.

## 기여와 공개 정책

- [CONTRIBUTING.md](CONTRIBUTING.md): 작성 규칙과 공개 전 체크리스트
- [SECURITY.md](SECURITY.md): 공개 콘텐츠 정책
- [강의 템플릿](docs/meta/lesson-template.md): 새 강의 작성 방법

## 라이선스

문서와 예제 코드는 [MIT License](LICENSE)로 배포한다.
