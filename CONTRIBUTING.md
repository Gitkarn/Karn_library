# Contributing

Use Korean prose and standard English technical terminology. Include learning goals, examples, execution principles, exercises and references. Distinguish language guarantees from implementation details. Use C17 and C++20 unless explicitly noted. Review SECURITY.md before committing. Run `mkdocs build --strict` and compile examples before submitting changes. The first code block of each lesson is included from `examples/` with `--8<--` (pymdownx.snippets); edit the example file, not the lesson.

C/C++ 강의 파일 이름은 번호 없는 서술형 슬러그(`docs/programming/c/pointers.md`)이고 번호는 nav 라벨과 제목에만 쓴다. C/C++ 예제는 강의 번호를 따라 `examples/<lang>/NN.*`로 두며 이름을 바꾸지 않는다. 슬러그를 바꾸면 이전 주소는 열리지 않으므로(리다이렉트 없음) 꼭 필요할 때만 바꾼다.

새 트랙의 강의를 쓸 때는 [강의 템플릿](docs/meta/lesson-template.md)을 따르고 `python3 -I scripts/lint_lessons.py`로 검사한다.

## 변경 절차

main 브랜치에 직접 푸시하지 않는다. 항상 아래 순서를 따른다.

1. 별도 브랜치에서 작업하고 main을 향한 풀 리퀘스트를 연다.
2. CI(커밋 신원 검사, pre-commit 훅 반복, 사이트 빌드, 비밀 스캔, 예제 검증)가 통과해야 한다.
3. 작성자 본인 외의 사람이 코드 리뷰를 한다.
4. 리뷰를 통과한 뒤 머지한다.

## 공개 전 체크리스트

공개 저장소이며 main에 머지되면 GitHub Pages로 자동 배포된다. 커밋과 풀 리퀘스트 전에 확인한다.

- [ ] 비공개 문서, 코드, 로그, 스크린샷, 호스트명, IP와 제3자의 프로젝트·고객·개인 이름이 없다.
- [ ] 예제는 독립적으로 작성했고 공개 자료로만 검증했다.
- [ ] 측정치는 본인의 공개 환경에서 취득했다.
- [ ] 노트북(`.ipynb`)과 이진 데이터를 추가하지 않았다. 실습은 `.py`만 커밋한다.
- [ ] 이미지의 EXIF와 화면 내 식별 정보를 확인했다.
- [ ] 데이터는 공개 라이선스 자료이거나 합성 데이터다.

## 푸시 전 보호 장치

[pre-commit](https://pre-commit.com/)으로 커밋 시 비밀정보, 큰 파일, 이진 데이터, 금칙어를 검사한다. CI와 같은 버전으로 설치한다.

```bash
pip install -r requirements-precommit.txt
pre-commit install
```

- `gitleaks` 훅: 스테이징된 변경에서 비밀정보를 검사한다. `.gitleaks.toml`이 기본 규칙에 이메일 형태 탐지를 더하고, `git@github.com`·`@example.com|org|net`·`@users.noreply.github.com`·GitHub의 고정 주소만 허용한다. 오탐이면 해당 줄에 `gitleaks:allow` 주석을 붙이기 전에 예제를 허용 도메인으로 바꾼다. 행렬 곱은 `a @ b`처럼 `@` 앞뒤를 띄운다(`A@B.weights`는 이메일로 읽힌다).
- `check-added-large-files` 훅: 500KB를 넘는 파일을 막는다.
- `no-binary-data` 훅: `.parquet`, `.pkl`, `.npy`, `.npz`, `.h5`, `.hdf5`, `.xlsx`, `.zip`, `.sqlite`, `.db`, `.ipynb` 등을 막는다. 실패하면 파일명만 출력한다. 확장자 전체를 `.gitignore`로 막지 않고 훅으로 막는 이유는 `git add -f`로 우회하게 만들기 때문이다.
- `denylist` 훅(`scripts/check_denylist.sh`): 저장소 밖의 금칙어 파일(`$KARN_DENYLIST`, 없으면 `~/.config/karn/denylist.txt`)로 추가된 줄을 검사한다. 한 줄에 하나씩 적으며 `#` 줄과 빈 줄은 무시한다. 추가된 줄과 파일 경로를 검사하며, 일치하면 용어 없이 파일명과 줄 번호만 출력하고(경로가 일치하면 모든 경로를 숨기고 건수만, 인용이 필요한 특수 문자 경로는 고정 문구로 출력) 커밋을 막는다. 파일이 없으면 경고만 출력하고 통과한다.
- 금칙어 파일은 저장소에 두지 않으며 CI에서도 사용하지 않는다.
- 로컬 훅은 `git commit --no-verify`나 훅 미설치로 우회된다. 그래서 CI가 pull request에서 `pre-commit run --all-files`로 `denylist`와 `gitleaks`를 뺀 훅을 반복하고(gitleaks는 아래 체크섬 검증 단계가 같은 `.gitleaks.toml`로 작업 트리와 전체 이력을 검사한다).
- 훅을 고쳤다면 통과 입력만 보지 말고, 실제로 실패해야 하는 파일(큰 파일, `.PARQUET`, 합성 이메일 등)을 스테이징해 실패하는지 확인한다. 인자 하나가 빠져도(예: `--enforce-all`) 훅은 조용히 통과한다.
- 자동 검사는 보조 수단이며 수동 검토를 대체하지 않는다.

## 데이터 정책

이 저장소에는 강의 예제에 필요한 최소한의 텍스트 데이터만 둔다.

- 커밋할 수 있는 데이터는 **강의 폴더(`examples/<트랙>/<강의>/`) 안의 소형 텍스트 CSV**(권장 100KB 이하, 훅 상한 500KB)와, 출처·라이선스·생성 방법을 적은 `README`뿐이다. 루트의 `data/`는 `.gitignore`로 제외되는 로컬 작업용 폴더다.
- 합성 데이터는 시드를 고정한 생성 스크립트로 만들고, 스크립트가 `assert`로 행 수·열·값 범위를 검증한다. 공개 데이터는 재배포가 허용된 것만 쓰고 라이선스를 적는다.
- 이진 데이터(`.parquet`, `.pkl`, `.npy`, `.npz`, `.h5`, `.xlsx`, `.zip`, `.sqlite` 등)와 `.ipynb`는 커밋하지 않는다. 압축된 이진 파일은 비밀 스캐너가 내용을 보지 못하고, 노트북은 출력 셀로 경로·토큰이 새기 쉽다. 노트북이 필요한 실습은 `.py`로 쓰고 `.expected`와 짝으로 둔다.
- 그림은 커밋하지 않고 빌드 때 생성한다(이미지 메타데이터에 생성 시각·시간대가 남는다).
- 큰 파일이나 위 형식이 정말 필요하면 먼저 이슈로 논의한다. 훅을 끄는 방식으로 우회하지 않는다.

## 커밋 신원

공개 이력에는 GitHub noreply 신원만 남긴다. 실명, 소속, 개인 이메일, 로컬 절대 경로는 커밋 메타데이터와 파일 어디에도 쓰지 않는다.

- 작성자 이메일은 `<숫자 ID>+<핸들>@users.noreply.github.com` 형식(`<핸들>@users.noreply.github.com`도 허용)이어야 한다. 커미터는 같은 형식이거나, GitHub이 웹에서 만드는 커밋의 고정 주소 `noreply@github.com`이어야 한다.
- 이 저장소의 로컬 설정에 고정한다. 전역 설정에 실명·개인 이메일이 있어도 로컬 설정이 우선한다.

```bash
git config --local user.name <핸들>
git config --local user.email <숫자 ID>+<핸들>@users.noreply.github.com
git log -1 --format='%an <%ae> | %cn <%ce>'   # 커밋 뒤마다 확인
```

숫자 ID와 noreply 주소는 GitHub 설정의 Emails 페이지에서 확인한다. 같은 페이지의 "Keep my email addresses private"와 "Block command line pushes that expose my email"도 켠다(계정 설정이라 저장소에서 강제할 수 없다). 잘못 만든 커밋은 `git commit --amend --reset-author`(마지막 커밋) 또는 `git rebase -r <기준> --exec 'git commit --amend --reset-author --no-edit'`로 고친다.

CI(`pull_request`)는 PR의 모든 커밋의 작성자·커미터 이메일을 위 형식으로 검사하고, 어긋나면 이메일 값 없이 커밋 해시와 "비-noreply 신원" 문구만 출력한다.

| 경우 | 처리 | 근거 |
|---|---|---|
| Dependabot 커밋 | 추가 허용 없이 통과 | 작성자가 봇의 noreply 주소이고 커미터가 GitHub의 고정 주소라 위 규칙으로 충분하다. |
| GitHub 웹 편집·병합 커밋의 커미터 `noreply@github.com` | 커미터에 한해 허용 | 개인 정보가 없고 기여자가 바꿀 수 없다. 작성자 자리에는 허용하지 않는다. |
| `push`(main) 이벤트 | 검사하지 않음 | main에는 PR 필수·관리자 포함·force-push 금지라 모든 커밋이 PR에서 먼저 검사된다. 병합 때 GitHub이 새로 만드는 커밋의 커미터는 위 고정 주소다. 병합 후 검사는 이미 공개된 뒤라 유출을 막지 못하고 배포만 막는다. |
| 그 밖의 주소 | 실패 | 허용 목록은 위 두 가지로 최소로 유지한다. |

한계: 검사 대상은 이메일 주소뿐이다. 이름 필드와 커밋 메시지(`Co-Authored-By` 줄 등)는 검사하지 않으므로 리뷰에서 확인한다.
