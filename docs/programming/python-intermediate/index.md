# Python 중급

[Python 입문](../python/index.md) 8강을 마친 뒤 작은 프로그램의 상태와 호출 규칙을 설계하는 과정입니다. 리스트와 딕셔너리를 만들고, 함수를 정의하고, 예외를 처리할 수 있으면 [01강](identity-and-copy.md)부터 시작할 수 있습니다. 열다섯 강의는 Python 3.12 이상에서 표준 라이브러리만 사용합니다.

## 학습 경로

객체를 어디까지 공유할지 정한 뒤 함수의 호출 규칙을 설계합니다. 이어 객체·순회·자원 관리 규약을 익히고, 실패를 테스트할 수 있는 명령줄 도구로 조립합니다. 배열의 뷰와 표 분석은 [데이터 사이언스 입문](../data-science/index.md)에서 별도로 배울 수 있습니다.

| 강의 | 학습 결과 | 상태 |
|---|---|---|
| [01. 객체 동일성·가변성·복사](identity-and-copy.md) | 동일성과 값 비교를 구분하고 중첩 설정에서 복사 범위를 결정한다 | 공개 |
| [02. 함수 인자 설계와 가변 기본값](parameter-design.md) | 위치·키워드 전용 인자를 사용하고 기본값의 공유를 제어한다 | 공개 |
| [03. 함수 객체·스코프·클로저](functions-and-closures.md) | 함수를 전달하고 캡처된 이름과 호출 시점의 값을 추적한다 | 공개 |
| [04. 데코레이터와 wraps](decorators-and-wraps.md) | 호출을 감싸면서 반환값·예외·함수 정보를 유지한다 | 공개 |
| [05. 인스턴스·클래스·메서드](classes-and-methods.md) | 인스턴스 상태와 클래스 상태를 나누고 메서드 바인딩을 설명한다 | 공개 |
| [06. 데이터 모델과 특수 메서드](special-methods.md) | 값 객체의 표현·동등성·해시 계약을 설계한다 | 공개 |
| [07. 데이터 클래스와 구성](dataclasses-and-composition.md) | 필드 초기화와 객체 조합으로 값과 동작의 경계를 정한다 | 공개 |
| [08. Iterable·Iterator·Generator](iterables-and-generators.md) | 여러 번 순회할 수 있는 입력과 한 번 소비하는 스트림을 구분한다 | 공개 |
| [09. 지연 처리 파이프라인](lazy-pipelines.md) | itertools로 여러 입력 스트림을 합치고 소비 시점을 검증한다 | 공개 |
| [10. 컨텍스트 매니저](context-managers.md) | with와 contextlib로 성공·실패 경로의 자원 정리를 보장한다 | 공개 |
| [11. 예외 경계와 복구](exception-boundaries.md) | 하위 예외를 연결하고 사용자에게 복구 가능한 실패를 전달한다 | 공개 |
| [12. 타입 힌트와 호출 계약](callable-contracts.md) | Callable과 Protocol로 호출 측이 기대하는 형태를 표현한다 | 공개 |
| [13. 모듈 경계와 명령줄 인터페이스](modules-and-cli.md) | 모듈 실행 진입점과 argparse 설정을 분리한다 | 공개 |
| [14. unittest와 경계 테스트](unittest-boundaries.md) | 임시 경로와 테스트 대역을 사용해 정상·오류 경로를 재현한다 | 공개 |
| [15. 종합 프로젝트 · 문서 검사 CLI](document-check-cli.md) | 텍스트 문서의 규칙 위반을 순회·집계하고 종료 코드와 결과를 테스트한다 | 공개 |

05~08강에서는 문서별 검사 상태를 만들고, 지적 사항의 중복을 집계하고, 규칙과 보고서를 구성합니다. 마지막으로 결과를 한 번 소비할지 저장해서 재순회할지 결정합니다. 09~12강에서는 검사 결과를 지연 처리하고, 읽기 자원을 정리하고, 파일 단위 오류에서 복구하고, 규칙의 호출 계약을 표현합니다. 13강에서 모듈 진입점을, 14강에서 임시 경로와 테스트 대역을 익힙니다. 15강에서는 앞선 개념을 합쳐 문서 검사 CLI의 출력과 종료 상태를 검증합니다.

중급을 마치면 [Python 심화 01강 속성 탐색과 Descriptor](../python-advanced/attribute-lookup-and-descriptors.md)에서 검사 설정이 어떻게 읽히는지 살펴볼 수 있습니다. [심화 학습 경로](../python-advanced/index.md)에서 전체 순서를 보고, [심화 05강](../python-advanced/task-groups-and-cancellation.md)에서 검사 작업을 묶어 실패와 취소를 처리하는 법을 살펴보세요. [심화 10강 동시 문서 검사기](../python-advanced/concurrent-document-checker.md)에서 같은 CLI를 동시 실행으로 확장합니다.
