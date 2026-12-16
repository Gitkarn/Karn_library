# Contributing

Use Korean prose and standard English technical terminology. Include learning goals, examples, execution principles, exercises and references. Distinguish language guarantees from implementation details. Use C17 and C++20 unless explicitly noted. Review SECURITY.md before committing. Run `mkdocs build --strict` and compile examples before submitting changes. The first code block of each lesson is included from `examples/` with `--8<--` (pymdownx.snippets); edit the example file, not the lesson.

C/C++ 강의 파일 이름은 번호 없는 서술형 슬러그(`docs/programming/c/pointers.md`)이고 번호는 nav 라벨과 제목에만 쓴다. C/C++ 예제는 강의 번호를 따라 `examples/<lang>/NN.*`로 두며 이름을 바꾸지 않는다. 슬러그를 바꾸면 이전 주소는 열리지 않으므로(리다이렉트 없음) 꼭 필요할 때만 바꾼다.

새 트랙의 강의를 쓸 때는 [강의 템플릿](docs/meta/lesson-template.md)을 따르고 `python3 -I scripts/lint_lessons.py`로 검사한다.

## 변경 절차

main 브랜치에 직접 푸시하지 않는다. 항상 아래 순서를 따른다.

1. 별도 브랜치에서 작업하고 main을 향한 풀 리퀘스트를 연다.
2. CI(사이트 빌드, 비밀 스캔, 예제 검증)가 통과해야 한다.
3. 작성자 본인 외의 사람이 코드 리뷰를 한다.
4. 리뷰를 통과한 뒤 머지한다.

## 공개 전 체크리스트

공개 저장소이며 main에 머지되면 GitHub Pages로 자동 배포된다. 커밋과 풀 리퀘스트 전에 확인한다.

- [ ] 비공개 문서, 코드, 로그, 스크린샷, 호스트명, IP와 제3자의 프로젝트·고객·개인 이름이 없다.
- [ ] 예제는 독립적으로 작성했고 공개 자료로만 검증했다.
- [ ] 측정치는 본인의 공개 환경에서 취득했다.
- [ ] 노트북을 추가했다면 출력을 제거했다.
- [ ] 이미지의 EXIF와 화면 내 식별 정보를 확인했다.
- [ ] 데이터는 공개 라이선스 자료이거나 합성 데이터다.

## 푸시 전 보호 장치

[pre-commit](https://pre-commit.com/)으로 커밋 시 비밀정보와 금칙어를 검사한다.

```bash
pip install pre-commit
pre-commit install
```

- `gitleaks` 훅: 스테이징된 변경에서 비밀정보를 검사한다.
- `denylist` 훅(`scripts/check_denylist.sh`): 저장소 밖의 금칙어 파일(`$KARN_DENYLIST`, 없으면 `~/.config/karn/denylist.txt`)로 추가된 줄을 검사한다. 한 줄에 하나씩 적으며 `#` 줄과 빈 줄은 무시한다. 추가된 줄과 파일 경로를 검사하며, 일치하면 용어 없이 파일명과 줄 번호만 출력하고(경로가 일치하면 모든 경로를 숨기고 건수만, 인용이 필요한 특수 문자 경로는 고정 문구로 출력) 커밋을 막는다. 파일이 없으면 경고만 출력하고 통과한다.
- 금칙어 파일은 저장소에 두지 않으며 CI에서도 사용하지 않는다.
- 자동 검사는 보조 수단이며 수동 검토를 대체하지 않는다.
