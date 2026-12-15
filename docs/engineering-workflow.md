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

Ubuntu/WSL GCC 환경을 기준으로 한다. ASan/UBSan은 일부 메모리 오류와 UB를 검출하지만 모든 오류나 데이터 경쟁을 검출하지는 않는다. 테스트는 실행 종료 상태를 확인하며 출력값 정답 검사는 별도 과제다.

## 공개 보안

CI는 Gitleaks로 현재 작업 트리를 검사한다. 과거 Git 이력은 검사 범위에 포함하지 않는다. 비밀정보 탐지는 회사 기밀의 수동 검토를 대체하지 않는다.
