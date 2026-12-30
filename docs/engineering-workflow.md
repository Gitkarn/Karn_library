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
python scripts/lint_lessons.py
mkdocs build --strict
python scripts/check_quiz_html.py
```

Ubuntu/WSL GCC 환경을 기준으로 한다. ASan/UBSan은 일부 메모리 오류와 UB를 검출하지만 모든 오류나 데이터 경쟁을 검출하지는 않는다.

Python·데이터 사이언스·Rust와 C·C++ 입문 트랙의 직접 해 보기 뼈대(`*_starter` 소스)는 실행해 종료 상태와 표준 오류(stderr)를 검사한다. 완성 예제의 표준 출력(stdout)은 소스와 같은 디렉터리에 있는 `.expected` 파일과 비교한다. Rust에서 의도한 컴파일 실패나 패닉은 실패 상태와 표준 오류에 지정된 진단이 있는지 확인한다.

C·C++ 심화의 번호가 붙은 예제는 결정적인 출력을 `examples/<lang>/expected/NN.txt`와 비교한다. C 17강은 분리 컴파일한 오브젝트를 링크한 실행 결과도 같은 기대 출력과 비교한다. 시간 측정 예제(`c/20`, `cpp/30`)와 C 지역성 벤치마크(`examples/c/benchmark/locality.c`)는 출력 형식과 실행마다 유지되어야 할 조건을 검사한다. 기대 출력은 64비트 Linux GCC에서 생성했다.

Rust 심화 13강은 C17 오브젝트를 분리 컴파일해 Rust 실행 파일과 테스트에 링크한다. `--sanitize`는 이 C 오브젝트에도 ASan·UBSan을 적용한다. 14강은 최적화 빌드에서 동등한 합계와 시간 출력의 형식을 검사한다. 15강은 순차·병렬 출력의 일치와 잘못된 입력의 종료 상태를 확인한다.

## 공개 보안

CI는 Gitleaks로 현재 작업 트리와 빌드에 가져온 커밋의 전체 조상 이력을 검사하며 결과는 항상 값을 가려서 출력한다. 풀 리퀘스트에서도 빌드와 비밀 스캔이 실행되고 배포는 main 브랜치에서만 실행된다. 비밀정보 탐지는 비공개 자료의 수동 검토를 대체하지 않는다.
