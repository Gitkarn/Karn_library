# Engineering workflow

## 소스에서 CPU까지

```mermaid
flowchart LR
    A["C / C++ source"] --> B["Compiler IR"]
    B --> C["Assembly"]
    C --> D["Machine code"]
    D --> E["CPU execution"]
```

위 그림은 개념적 흐름이며 컴파일러가 반드시 중간 파일을 생성하는 것은 아니다.

## 로컬 검증

```bash
python scripts/test_examples.py
python scripts/test_examples.py --sanitize
mkdocs build --strict
```

Ubuntu/WSL GCC 환경을 기준으로 한다. ASan/UBSan은 일부 메모리 오류와 UB를 검출하지만 모든 오류나 데이터 경쟁을 검출하지는 않는다. 테스트는 강의에 포함된 예제 파일을 실행해 종료 상태와 표준 출력을 확인한다(Python·데이터 사이언스·Rust의 직접 해 보기 뼈대는 종료 상태만, 의도한 컴파일 실패·패닉 예제는 오류 코드와 문구를 확인한다). 결정적인 출력은 `examples/<lang>/expected/NN.txt`와 비교하고, 시간 측정처럼 실행마다 달라지는 예제(`c/20`, `cpp/30`)는 형식과 불변식만 검사한다. 기대 출력은 64비트 Linux GCC에서 생성했다.

## 공개 보안

CI는 Gitleaks로 현재 작업 트리와 빌드에 가져온 커밋의 전체 조상 이력을 검사하며 결과는 항상 값을 가려서 출력한다. 풀 리퀘스트에서도 빌드와 비밀 스캔이 실행되고 배포는 main 브랜치에서만 실행된다. 비밀정보 탐지는 비공개 자료의 수동 검토를 대체하지 않는다.
