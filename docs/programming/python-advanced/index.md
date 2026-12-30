# Python 심화

[Python 중급](../python-intermediate/index.md)의 객체 모델, 자원 정리와 테스트를 바탕으로 속성 탐색에서 동시성·성능까지 다루는 경로입니다. 01~10강은 공개되었으며 Python 3.12 이상에서 표준 라이브러리로 예제를 실행할 수 있습니다.

[중급 15강 문서 검사 CLI](../python-intermediate/document-check-cli.md)에서 정한 옵션, 검사 규칙, 오류 경계를 계속 활용합니다. 01강에서 옵션이 어떻게 읽히는지 살펴보고, 02강에서 여러 클래스가 검사 단계에 참여할 때의 탐색 순서를 검증합니다. 03강에서 참조 관계와 파일 정리 시점을 구분한 뒤, 04강에서 파일 읽기를 기다리는 동안 이벤트 루프가 다른 작업을 진행할 수 있도록 연결합니다. 05강에서 실패·취소 뒤 자원 정리를 확인하고, 06강에서 읽기와 계산의 실행 위치를 선택합니다. 07강에서 입력 대기열과 작업자 수를 제한한 뒤, 08강에서 동일한 검사 결과를 기준으로 반복 호출과 처리 시간을 비교합니다. 09강에서 할당의 범위와 캐시·스트리밍의 비용을 확인하고, 10강에서 같은 CLI 계약을 유지하는 동시 문서 검사기를 완성합니다.

| 강의 | 학습 결과 | 상태 |
|---|---|---|
| [01. 속성 탐색과 Descriptor](attribute-lookup-and-descriptors.md) | 인스턴스 딕셔너리와 descriptor의 우선순위로 property와 메서드를 설명한다 | 공개 |
| [02. MRO와 협력적 상속](mro-and-cooperative-inheritance.md) | 다중 상속에서 탐색 순서를 확인하고 super 호출 계약을 검증한다 | 공개 |
| [03. 참조·순환·약한 참조](cycles-and-weak-references.md) | 객체 수명과 자원 정리 시점을 나누고 weakref가 필요한 경계를 찾는다 | 공개 |
| [04. 코루틴과 이벤트 루프](coroutines-and-event-loop.md) | 코루틴 생성·실행·중단을 구분하고 블로킹 호출을 식별한다 | 공개 |
| [05. TaskGroup·취소·시간 제한](task-groups-and-cancellation.md) | 작업 실패를 전파하고 취소나 시간 초과 뒤 자원 정리를 검증한다 | 공개 |
| [06. 스레드·프로세스·실행기](threads-processes-and-executors.md) | 작업의 병목과 데이터 전달 비용에 맞춰 실행기를 선택한다 | 공개 |
| [07. 큐·흐름 제어·종료](bounded-queues-and-shutdown.md) | 처리량에 맞춰 대기열을 제한하고 작업자 종료와 오류 전달을 설계한다 | 공개 |
| [08. 실행 시간 측정과 프로파일링](timing-and-profiling.md) | timeit과 cProfile로 병목 가설을 세우고 동일 작업에서 비교한다 | 공개 |
| [09. 메모리 측정과 최적화](memory-measurement.md) | tracemalloc으로 할당을 추적하고 캐시·스트리밍의 비용을 비교한다 | 공개 |
| [10. 종합 프로젝트 · 동시 문서 검사기](concurrent-document-checker.md) | 중급 CLI를 확장해 작업 수를 제한하고 순차 기준 결과·취소·성능을 검증한다 | 공개 |
