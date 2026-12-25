# 로드맵

<span id="현재-구성-문서-버전-v047"></span>
<span id="현재-구성-문서-버전-v048"></span>
<span id="현재-구성-문서-버전-v049"></span>
<span id="현재-구성-문서-버전-v0410"></span>

<span id="현재-구성-문서-버전-v0411"></span>

<span id="현재-구성-문서-버전-v0412"></span>

<span id="현재-구성-문서-버전-v0413"></span>

<span id="현재-구성-문서-버전-v0414"></span>

<span id="현재-구성-문서-버전-v0415"></span>

<span id="현재-구성-문서-버전-v0416"></span>

## 현재 구성 (문서 버전 v0.4.17)

문서 버전은 강의 편집본의 버전이다. 사이트의 저장소 배지는 GitHub의 최신 정식 릴리스 버전을 표시한다.

| 트랙 | 강의 | 비고 |
|---|---|---|
| [Python 입문](programming/python/index.md) | 8강 | 프로그래밍이 처음인 독자를 위한 과정 |
| [데이터 사이언스 입문](programming/data-science/index.md) | 25강 | NumPy·pandas·통계·수학·머신러닝 입문 |
| [Rust 입문](programming/rust/index.md) | 10강 | 00~09강 |
| [C](programming/c/index.md) | 28강 | 입문 8강(00~07) → 언어 심화·메모리·저수준·성능 20강(01~20) |
| [C++](programming/cpp/index.md) | 38강 | 입문 8강(00~07) → 핵심 언어부터 동시성·성능까지 30강(01~30강 심화) |

- Python·데이터 사이언스·Rust·C 입문·C++ 입문 강의는 모두 이론, 예시, 직접 해 보기, 퀴즈, 요약 순서로 구성한다. C·C++의 2단계 이후 강의는 구성이 다르다. C++20 [01강 타입과 초기화](programming/cpp/types-and-initialization.md), [02강 const와 constexpr](programming/cpp/const-and-constexpr.md), [03강 함수](programming/cpp/functions.md), [04강 오버로딩](programming/cpp/overloading.md), [05강 참조](programming/cpp/references.md), [06강 포인터](programming/cpp/pointers.md), [07강 스코프](programming/cpp/scope.md), [08강 객체 수명](programming/cpp/object-lifetime.md), [09강 클래스](programming/cpp/classes.md), [10강 생성자](programming/cpp/constructors.md) 및 [12강 RAII](programming/cpp/raii.md)~[30강 프로파일링](programming/cpp/profiling.md)은 실습과 별도로 확인 퀴즈를 제공한다.
- 강의에 포함된 예제 파일은 CI가 컴파일하거나 실행하고, 출력이 정해진 예제는 출력을 검사하며(직접 해 보기 뼈대는 종료 상태만, 의도한 컴파일 실패·패닉 예제는 오류 코드와 문구를 확인), C·C++의 모든 단계 예제는 ASan/UBSan으로도 검증한다. 실행 시간처럼 매번 달라지는 출력은 형식만 확인한다.
- 실습 형식은 트랙마다 다르다. Python·데이터 사이언스 강의의 직접 해 보기와 퀴즈 확인 코드는 `.py`, Rust 강의는 `.rs`, C 입문 강의는 `.c`, C++ 입문 강의는 `.cpp` 파일이다. C·C++의 2단계 이후 강의는 본문의 "실습 및 해설" 절에 문제와 해설을 두고 별도의 실습 코드 파일은 없다.
- 어느 트랙에서도 Jupyter 노트북(`.ipynb`)은 쓰지 않는다.

## 방향

- C와 C++는 각각 1단계 입문부터 단계별로 학습한다. 기존 강의 번호는 단계와 함께 표기한다. 예를 들어 C 1단계 01강은 변수와 입출력, C 2단계 01강은 자료형과 변수다.
- 일반 교과서 수준의 공개 지식만 다룬다.

## 예정

아래는 아직 공개하지 않은 항목이며 링크가 없다. 순서와 일정은 정해지지 않았다.

- Rust 중급 과정
