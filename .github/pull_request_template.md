## 변경 내용

## 공개 전 체크리스트

- [ ] 비공개 문서, 코드, 로그, 스크린샷, 호스트명, IP와 제3자의 프로젝트·고객·개인 이름이 없다.
- [ ] 예제는 독립적으로 작성했고 공개 자료로만 검증했다.
- [ ] 측정치는 본인의 공개 환경에서 취득했다.
- [ ] `.ipynb`를 커밋하지 않았다(실습은 `.py`만). 이진 데이터(`.parquet`, `.pkl`, `.npy`, `.xlsx`, `.zip` 등)도 없다.
- [ ] 그림은 빌드 때 생성한다. 이미지를 커밋했다면 EXIF와 화면 내 식별 정보를 확인했다.
- [ ] 데이터는 공개 라이선스 자료이거나 합성 데이터이고, 강의 폴더 안의 소형 텍스트 CSV(100KB 이하)와 출처·라이선스·생성 방법 `README`만 있다. 모든 파일의 500KB 상한(훅)은 별도의 안전망이다.
- [ ] 신원: 작성자는 GitHub noreply 주소(`*@users.noreply.github.com`)만, 커미터는 noreply 주소 또는 GitHub 플랫폼의 고정 주소 `noreply@github.com`만, 커밋 메시지의 모든 이메일(트레일러 포함)은 noreply 주소와 `noreply@github.com`·`noreply@anthropic.com`만 쓴다(예외는 Dependabot 서명 트레일러 한 줄뿐: 제목이 아니고 빈 줄 바로 뒤에 오는 마지막 비어 있지 않은 줄이며 정확히 일치하고 한 번만 나올 때, 자세한 조건은 CONTRIBUTING.md). 이름 필드·트레일러 이름에 실명이 없다(자동 검사 대상이 아니라 직접 확인).
- [ ] `pre-commit install`로 훅을 설치했고 통과했다.
- [ ] `python scripts/test_examples.py`와 `mkdocs build --strict`를 실행했다.
- [ ] main이 아닌 브랜치에서 작업했다. CI 통과와 작성자 본인 외의 코드 리뷰를 거친 뒤 머지한다.
