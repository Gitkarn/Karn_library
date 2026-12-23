---
title: 데이터 사이언스 개요
---

# 데이터 사이언스 입문: NumPy·pandas·통계·수학·머신러닝

[Python 입문](../python/index.md) 8강을 마친 독자를 위한 데이터 과정의 첫 단계입니다. 숫자 배열 라이브러리 NumPy, 표 데이터 라이브러리 pandas, 그리고 그 위에서 하는 통계 기초(기술통계·확률·확률분포·표본분포·신뢰구간·가설검정), 데이터 분석과 머신러닝의 바탕이 되는 수학 기초(벡터와 행렬, 미분과 기울기 벡터, 경사하강법, 선형대수 요약), 그 수학을 쓰는 머신러닝 입문(문제 유형과 데이터 분리, 선형회귀, 로지스틱 회귀, 평가지표와 데이터 누수, 결정 트리와 앙상블, 과적합과 교차검증, 미니 프로젝트)을 다룹니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서이고, 강의에 포함된 예제 파일은 CI가 실행하고, 출력이 정해진 예제는 출력까지 검사합니다(직접 해 보기 뼈대는 오류 없이 실행되는지만 봅니다). 일반 교과서 수준의 공개 지식만 다루며, 데이터는 코드 안의 숫자와 작은 표(딕셔너리), `np.arange`, 시드를 고정한 난수로 만들어 별도의 데이터 파일이 없습니다.

## 학습 경로

배열 만들기와 모양 → 인덱싱과 마스크 → 벡터 연산과 브로드캐스팅 → 정렬·누적·`where` → 난수와 선형대수 → pandas의 Series·DataFrame과 선택 → 결측치와 그룹 집계 → 기술통계 → 확률 기초와 시뮬레이션 → 확률분포 → 표본분포와 중심극한정리 → 신뢰구간 → 가설검정 → 벡터와 행렬 → 미분과 기울기 벡터 → 경사하강법 → 선형대수 요약 → 표 합치기와 피벗 → 머신러닝이란 → 선형회귀 → 로지스틱 회귀와 분류 → 평가지표와 데이터 누수 → 결정 트리와 앙상블 → 과적합과 교차검증 → 미니 프로젝트. 앞 강의의 개념을 뒤 강의가 다시 쓰므로 순서대로 읽는 것을 권합니다. 파이썬 입문과 달리 NumPy·pandas 설치가 필요하며, 설치 방법은 각 강의의 예시 절에 있습니다(한 번의 설치로 둘 다 들어옵니다). 통계 강의와 수학 강의(08~17)와 19강은 NumPy만 쓰고, 20~25강은 scikit-learn도 씁니다. 같은 `pip install -r requirements-data.txt`에 scikit-learn과 그것이 끌어오는 패키지(scipy 등)도 들어 있어 설치가 더 큽니다. 설치할 버전은 저장소의 `requirements-data.txt`에 고정되어 있습니다.

| 강의 | 주제 | 상태 |
|---|---|---|
| [01. 배열 만들기와 모양](numpy-arrays-and-shape.md) | `ndarray`, dtype, `shape`, `arange`, `linspace`, `reshape` | 공개 |
| [02. 인덱싱, 슬라이싱, 불리언 마스크](numpy-indexing-and-masks.md) | 원소 고르기, 뷰와 복사, 조건으로 거르기 | 공개 |
| [03. 벡터 연산과 브로드캐스팅](numpy-vectorization-and-broadcasting.md) | 요소별 연산, 모양 맞추기, `sum`·`mean`과 `axis` | 공개 |
| [04. 정렬·집합·누적과 축 연산](numpy-sorting-and-cumulative.md) | `sort`, `argsort`, `unique`, `cumsum`, `argmax`, `where` | 공개 |
| [05. 난수와 선형대수 입문](numpy-random-and-linear-algebra.md) | `default_rng`, 시뮬레이션, `@`, `solve` | 공개 |
| [06. pandas 첫걸음: Series와 DataFrame](pandas-series-and-dataframe.md) | `Series`, `DataFrame`, `loc`와 `iloc`, 불리언 마스크 | 공개 |
| [07. 결측치와 그룹 집계](pandas-missing-and-groupby.md) | `NaN`, `dropna`, `fillna`, `groupby`, `sort_values`, 복사본 | 공개 |
| [08. 기술통계: 중심과 퍼짐](stats-descriptive-statistics.md) | 평균·중앙값·최빈값, `ddof`, 사분위수, 이상치, z-점수 | 공개 |
| [09. 확률 기초와 시뮬레이션](stats-probability-and-simulation.md) | 조건부확률, 독립, 기댓값, 큰 수의 법칙 | 공개 |
| [10. 확률분포](stats-probability-distributions.md) | 확률변수, 이항분포, 정규분포, `math.erf` | 공개 |
| [11. 표본분포와 중심극한정리](stats-sampling-and-clt.md) | 표준오차, 중심극한정리, 큰 수의 법칙과의 구분 | 공개 |
| [12. 신뢰구간 입문](stats-confidence-intervals.md) | 점추정, `x̄ ± z·s/√n`, 커버리지, 부트스트랩 | 공개 |
| [13. 가설검정 입문](stats-hypothesis-testing.md) | p-값, 1종·2종 오류, 검정력, 순열검정 | 공개 |
| [14. 벡터와 행렬](math-vectors-and-matrices.md) | 노름, 내적과 직교, 행렬×벡터, 행렬 곱의 모양과 교환법칙 | 공개 |
| [15. 미분과 기울기 벡터](math-derivatives-and-gradients.md) | 도함수, 편미분, 기울기 벡터, 중심차분 검사 | 공개 |
| [16. 경사하강법](math-gradient-descent.md) | 손실함수, 학습률과 수렴 조건, 기울기 크기로 멈추기, 국소 최솟값·안장점, 작은 직선 맞추기 | 공개 |
| [17. 선형대수 요약: 역행렬·고유값·SVD](math-linear-algebra-summary.md) | 2×2 행렬식·역행렬과 `solve`, 고유값·고유벡터, `svd`, 랭크 | 공개 |
| [18. 표 합치기와 피벗](pandas-combining-and-pivoting.md) | `concat`, `merge`, 키 검증, `pivot_table` | 공개 |
| [19. 머신러닝이란](ml-what-is-machine-learning.md) | 지도·비지도, 회귀·분류, 특성과 레이블, 모델·손실·최적화, 평균·다수결 기준선, 훈련·검증·테스트 분리 | 공개 |
| [20. 선형회귀](ml-linear-regression.md) | 최소제곱, 정규방정식·`lstsq`·경사하강법, `LinearRegression`, 테스트 MSE·R² | 공개 |
| [21. 로지스틱 회귀와 분류](ml-logistic-regression.md) | 시그모이드, 결정 경계, 교차 엔트로피, 경사하강법, `LogisticRegression`의 `alpha`, 분리 가능 데이터 | 공개 |
| [22. 평가지표와 데이터 누수](ml-metrics-and-leakage.md) | 혼동행렬, 정확도·정밀도·재현율·F1, 임계값, 데이터 누수 세 가지 | 공개 |
| [23. 결정 트리와 앙상블](ml-decision-trees-and-ensembles.md) | 지니 불순도와 정보 이득, `DecisionTreeClassifier`의 `max_depth`, 깊이와 훈련·검증 정확도, 트리의 불안정성, 랜덤 포레스트, XOR형 데이터 | 공개 |
| [24. 과적합과 교차검증](ml-overfitting-and-cross-validation.md) | 과소적합·과적합, k-겹과 층화, `cross_val_score`의 기본값, 하이퍼파라미터 선택과 테스트 세트, `Pipeline` | 공개 |
| [25. 미니 프로젝트](ml-mini-project.md) | 문제 정의·분할·기준선, 훈련 세트의 교차검증 비교, 테스트 한 번, 점검표 | 공개 |

머신러닝 입문은 25강에서 끝납니다. 딥러닝·고급 모델·특성 공학 같은 주제는 이 과정에 없으며, 이어 공부할 방향이지 일정이 아닙니다.

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
