# 데이터 사이언스 입문: NumPy

[Python 입문](../python/index.md) 8강을 마친 독자를 위한 데이터 과정의 첫 단계입니다. 숫자 배열 라이브러리 NumPy를 다룹니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서이고, 모든 예제 코드는 CI가 실행해 출력까지 검사합니다. 일반 교과서 수준의 공개 지식만 다루며, 데이터는 코드 안의 숫자, `np.arange`, 시드를 고정한 난수로 만들어 별도의 데이터 파일이 없습니다.

## 학습 경로

배열 만들기와 모양 → 인덱싱과 마스크 → 벡터 연산과 브로드캐스팅 → 정렬·누적·`where` → 난수와 선형대수. 앞 강의의 개념을 뒤 강의가 다시 쓰므로 순서대로 읽는 것을 권합니다. 파이썬 입문과 달리 NumPy 설치가 필요하며, 설치 방법은 첫 강의에 있습니다. 설치할 버전은 저장소의 `requirements-data.txt`에 고정되어 있습니다.

| 강의 | 주제 | 상태 |
|---|---|---|
| [01. 배열 만들기와 모양](numpy-arrays-and-shape.md) | `ndarray`, dtype, `shape`, `arange`, `linspace`, `reshape` | 공개 |
| [02. 인덱싱, 슬라이싱, 불리언 마스크](numpy-indexing-and-masks.md) | 원소 고르기, 뷰와 복사, 조건으로 거르기 | 공개 |
| [03. 벡터 연산과 브로드캐스팅](numpy-vectorization-and-broadcasting.md) | 요소별 연산, 모양 맞추기, `sum`·`mean`과 `axis` | 공개 |
| [04. 정렬·집합·누적과 축 연산](numpy-sorting-and-cumulative.md) | `sort`, `argsort`, `unique`, `cumsum`, `argmax`, `where` | 공개 |
| [05. 난수와 선형대수 입문](numpy-random-and-linear-algebra.md) | `default_rng`, 시뮬레이션, `@`, `solve` | 공개 |
| 06. pandas 입문 | 표 형태 데이터 맛보기 | 예정 |

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
