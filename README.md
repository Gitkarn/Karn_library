# Karn Library

공개 기술 학습 저장소. [사이트](https://gitkarn.github.io/Karn_library/)

C/C++ 심화 시리즈: C17 20강, C++20 30강(11~30강은 초안). 입문 수준의 C·C++ 과정은 후속으로 신설할 예정이다.

## 강의 목차

- [C17 강의](docs/programming/c/index.md)
- [C++20 강의](docs/programming/cpp/index.md)
- [Roadmap](docs/roadmap.md)

## 로컬 빌드와 검증

Ubuntu/WSL GCC 환경 기준이다. 자세한 내용은 [Engineering workflow](docs/engineering-workflow.md)를 참고한다.

```bash
pip install -r requirements.txt
python scripts/test_examples.py
python scripts/test_examples.py --sanitize
mkdocs build --strict
mkdocs serve
```

Rust 예제를 검증하려면 `rustc` 1.85 이상(에디션 2024)이 필요하다. 없으면 `test_examples.py`가 실패하며, Rust 없이 나머지만 확인할 때는 `--track python`처럼 트랙을 지정한다(`--track`은 반복할 수 있다).

데이터 사이언스 트랙의 NumPy·pandas·scikit-learn 예제는 `pip install -r requirements-data.txt`로 고정한 버전이 설치되어 있어야 하며, 없거나 다르면 `test_examples.py`가 실패한다. NumPy·pandas·scikit-learn 없이 다른 트랙만 확인할 때도 `--track python`처럼 지정한다.

## 기여와 공개 정책

- [CONTRIBUTING.md](CONTRIBUTING.md): 작성 규칙과 공개 전 체크리스트
- [SECURITY.md](SECURITY.md): 공개 콘텐츠 정책
- [강의 템플릿](docs/meta/lesson-template.md): 새 강의 작성 방법

## 라이선스

문서와 예제 코드는 [MIT License](LICENSE)로 배포한다.
