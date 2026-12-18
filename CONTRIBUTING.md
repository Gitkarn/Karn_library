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
- [ ] `.ipynb`와 이진 데이터를 추가하지 않았다. 실습은 `.py`만 커밋한다.
- [ ] 데이터는 강의 폴더 안의 소형 텍스트 CSV(100KB 이하)이고 출처·라이선스·생성 방법을 적은 `README`가 있다.
- [ ] 그림은 빌드 때 생성하는 것이 원칙이다. 이미지를 커밋한다면 EXIF와 화면 내 식별 정보를 확인했다.
- [ ] 데이터는 공개 라이선스 자료이거나 합성 데이터다.

## 푸시 전 보호 장치

[pre-commit](https://pre-commit.com/)으로 커밋 시 비밀정보, 큰 파일, 이진 데이터, 금칙어를 검사한다. CI와 같은 버전으로 설치한다.

```bash
pip install -r requirements-precommit.txt
pre-commit install
```

- `gitleaks` 훅: 스테이징된 변경에서 비밀정보를 검사한다. `.gitleaks.toml`이 기본 규칙에 이메일 형태 탐지를 더하고, `git@github.com`·`@example.com|org|net`·`@users.noreply.github.com`·GitHub의 고정 주소만 허용한다. 오탐이면 줄 안에 gitleaks의 줄 단위 허용 주석(gitleaks 문서의 `allow` 표기)을 붙이지 말고 예제를 허용 도메인으로 바꾼다. 그 주석이 든 줄은 검사에서 통째로 빠지기 때문이다. 행렬 곱은 `a @ b`처럼 `@` 앞뒤를 띄운다. 띄우지 않은 `이름@이름.단어` 모양은 이메일로 읽힌다. `mkdocs build`가 만드는 `site/`(gitignore 대상)의 미니파이된 JS는 이메일 규칙에 걸리므로, 로컬에서 `gitleaks dir`를 실행할 때는 빌드 전에 하거나 `site/`를 지운 뒤 한다. CI는 빌드 전에 검사한다. `.gitleaks.toml`의 경로 예외는 한 곳뿐이며, Dependabot 트레일러의 GitHub 공개 지원 주소(정확 일치값)를 `.github/workflows/deploy.yml`·`CONTRIBUTING.md`·`.github/pull_request_template.md` 세 경로에서만 허용한다. 그 밖의 경로와 값에는 이메일 규칙이 그대로 적용된다.
- `check-added-large-files` 훅: 500KB를 넘는 모든 파일을 막는다. 아래 데이터 정책의 100KB와는 별개인 전역 안전망이다.
- `no-binary-data` 훅(`scripts/check_data_files.py`): 다섯 가지를 검사한다. ① 심볼릭 링크와 역슬래시(`\`)가 든 경로는 어디서든 막는다. ② 이름의 어느 확장자 조각이든 아카이브·직렬화·DB·노트북 형식(`.zip .tar .gz .bz2 .xz .7z .parquet .feather .pkl .npy .npz .h5 .xlsx .sqlite .db .ipynb` 등)이면 대소문자와 이중 확장자(`.csv.gz`, `x.ipynb.txt`)를 가리지 않고 막는다. ③ 내용에 NUL 바이트가 있거나 UTF-8로 읽히지 않으면 확장자와 관계없이 막는다. ④ 그림·글꼴(`png jpg jpeg gif ico webp woff woff2 ttf otf`)은 `docs/` 아래의 정적 자산이고 파일 앞머리가 확장자와 맞을 때만 허용한다(WebP는 `RIFF`와 오프셋 8의 `WEBP`까지 확인). ⑤ 강의 데이터는 `.csv`만 허용하며, 실제 강의 폴더(`examples/<트랙>/<슬러그>/`, 같은 슬러그의 `docs/programming/<트랙>/<슬러그>.md`가 있는 곳)에서 100KB(102,400바이트) 이하일 때만 통과한다. `.tsv .json .jsonl .txt`는 새 데이터로 허용하지 않으며, 이미 쓰는 역할별 파일(루트의 `requirements*.txt`, C/C++ 기대 출력 `examples/{c,cpp}/expected/NN.txt`)만 이름·위치로 허용한다. 실패하면 정책 한 줄과 이스케이프한 파일명·사유만 출력한다. 출처 `README`(`.md`)의 유무와 합성 데이터 생성 스크립트는 자동으로 검사하지 않으므로 리뷰에서 확인한다. 확장자 전체를 `.gitignore`로 막지 않고 훅으로 막는 이유는 `git add -f`로 우회하게 만들기 때문이다.
- `denylist` 훅(`scripts/check_denylist.sh`): 저장소 밖의 금칙어 파일(`$KARN_DENYLIST`, 없으면 `~/.config/karn/denylist.txt`)로 추가된 줄을 검사한다. 한 줄에 하나씩 적으며 `#` 줄과 빈 줄은 무시한다. 추가된 줄과 파일 경로를 검사하며, 일치하면 용어 없이 파일명과 줄 번호만 출력하고(경로가 일치하면 모든 경로를 숨기고 건수만, 인용이 필요한 특수 문자 경로는 고정 문구로 출력) 커밋을 막는다. 파일이 없으면 경고만 출력하고 통과한다.
- 소유자 개인 파일인 `~/.config/karn/denylist.txt`의 금칙어는 CI에서 실행되지 않으며, 그 내용은 저장소에 두지 않는다.
- `check_pii_patterns` 훅(`scripts/check_pii_patterns.py`, 표준 라이브러리만): gitleaks와 별개인 단순 검사다. gitleaks의 기본 경로 예외와 줄 안 허용 주석의 영향을 받지 않도록 줄·경로 단위 억제 수단이 없다. `git ls-files` 전체의 텍스트 파일(`.svg` 포함, 이진 파일 제외)과 PR·main 푸시에서 새로 들어온 커밋 메시지에서 이메일, 사설 IPv4(10.x·172.16~31.x·192.168.x), 한국 전화번호 형태, `.internal`·`.corp`·`.local` 류 호스트를 찾는다. 허용은 스크립트의 정확한 목록뿐이다(예약 도메인 `example.com|org|net`·`.test`·`.example`·`.invalid`·`.localhost`, GitHub noreply 계열, `git@github.com`, `noreply@anthropic.com`, Dependabot 트레일러 한 줄). 실패하면 값이 아니라 `파일:줄`과 종류만 출력한다. 오탐이면 예제를 예약 도메인·문서용 주소(`192.0.2.x`, `198.51.100.x`, `203.0.113.x`)로 바꾸고, 정말 필요한 고정 문자열만 근거 주석과 함께 스크립트의 허용 목록에 추가한다.
- 로컬 훅은 `git commit --no-verify`나 훅 미설치로 우회된다. 그래서 CI가 pull request에서 `pre-commit run --all-files`로 `denylist`와 `gitleaks`를 뺀 훅(큰 파일, 이진 데이터·데이터 파일 정책, `check_pii_patterns`)을 반복한다. gitleaks는 CI의 체크섬 검증 단계가 같은 `.gitleaks.toml`로 작업 트리와 전체 이력을 검사한다. `denylist`는 저장소 밖 금칙어 파일이 필요해 로컬에서만 동작한다.
- 훅을 고쳤다면 통과 입력만 보지 말고, 실제로 실패해야 하는 파일(큰 파일, `.PARQUET`, 합성 이메일 등)을 스테이징해 실패하는지 확인한다. 인자 하나가 빠져도(예: `--enforce-all`) 훅은 조용히 통과한다.
- 자동 검사는 보조 수단이며 수동 검토를 대체하지 않는다.

## 데이터 정책

이 저장소에는 강의 예제에 필요한 최소한의 텍스트 데이터만 둔다.

- 커밋할 수 있는 데이터는 **강의 폴더(`examples/<트랙>/<강의>/`) 안의 소형 텍스트 CSV**(**100KB 이하**: 강의 데이터 정책이며 `no-binary-data` 훅이 강제한다)와, 출처·라이선스·생성 방법을 적은 `README`뿐이다. 모든 파일에 적용되는 500KB 상한(`check-added-large-files`)은 별도의 안전망이다. 루트의 `data/`는 `.gitignore`로 제외되는 로컬 작업용 폴더다.
- 합성 데이터는 시드를 고정한 생성 스크립트로 만들고, 스크립트가 `assert`로 행 수·열·값 범위를 검증한다. 공개 데이터는 재배포가 허용된 것만 쓰고 라이선스를 적는다.
- 이진 데이터(`.parquet`, `.pkl`, `.npy`, `.npz`, `.h5`, `.xlsx`, `.zip`, `.sqlite` 등)와 `.ipynb`는 커밋하지 않는다(위 `no-binary-data` 훅이 pre-commit과 CI에서 확장자와 내용으로 막는다). 압축된 이진 파일은 비밀 스캐너가 내용을 보지 못하고, 노트북은 출력 셀로 경로·토큰이 새기 쉽다. 노트북이 필요한 실습은 `.py`로 쓰고 `.expected`와 짝으로 둔다.
- 그림은 커밋하지 않고 빌드 때 생성한다(이미지 메타데이터에 생성 시각·시간대가 남는다). 훅은 `docs/` 밖의 새 그림을 거부하고 `docs/` 아래 그림은 형식만 확인하므로, 이미지를 커밋하려면 리뷰에서 EXIF와 화면 내 식별 정보를 확인한다.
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

CI(`pull_request`와 main의 `push`)는 PR의 모든 커밋(푸시는 이전 머리 이후의 새 커밋)에 대해 ① 작성자·커미터 이메일을 위 형식으로, ①′ 작성자·커미터 이름을 저장소의 공개 핸들(작성자는 `dependabot[bot]`도, 커미터는 GitHub 웹 커밋의 서비스 이름 `GitHub`도)로, ② 커밋 메시지 전체(`Co-authored-by`·`Signed-off-by` 등 모든 트레일러 포함)의 이메일 형식 문자열을 `*@users.noreply.github.com`, `noreply@github.com`, `noreply@anthropic.com`(Claude 공동 작성자 트레일러)만 허용하도록 검사한다. 예외는 Dependabot이 커밋 메시지 끝에 붙이는 `Signed-off-by: dependabot[bot] <GitHub 공개 지원 주소>` 트레일러 한 줄뿐이다(주소는 `.github/workflows/deploy.yml`의 `trailer` 변수에 있다). 이 줄이 ① 메시지의 마지막 비어 있지 않은 줄이고 ② 줄 전체가 글자 하나까지 같으며 ③ 메시지에 정확히 한 번만 나오고 ④ 제목(첫 비어 있지 않은 줄)이 아니며 ⑤ 바로 앞 줄이 빈 줄(트레일러 구역의 시작)일 때에 한해 그 한 줄만 검사에서 뺀다. 하나라도 어긋나면(제목뿐인 메시지, 제목·본문 중간에 있거나, 반복되거나, 앞에 빈 줄이 없거나, 뒤에 다른 줄이 붙으면) 아무것도 빼지 않아 주소가 그대로 걸린다. 주소만 따로 허용하지 않는다. 어긋나면 이메일·이름 값 없이 커밋 해시와 "비-noreply 신원"·"허용되지 않은 이름" 문구만 출력한다. 같은 범위의 커밋 메시지에는 `check_pii_patterns`도 실행한다(위 `check_pii_patterns` 훅). 메시지에는 `user@example.com` 같은 예시 주소도 쓰지 않는다.

| 경우 | 처리 | 근거 |
|---|---|---|
| Dependabot 커밋 | 작성자·커미터는 위 규칙으로 통과, 제목이 아니고 빈 줄 바로 뒤에 오는 마지막 비어 있지 않은 줄이 정확히 일치하는 Dependabot 서명 트레일러이며 그 줄이 한 번만 나올 때 그 한 줄만 제외 | 작성자는 봇의 noreply 주소, 커미터는 GitHub의 고정 주소다. 트레일러의 주소는 GitHub의 공개 지원 주소이며 개인 정보가 아니다. 같은 주소라도 다른 이름·다른 트레일러·제목(제목뿐인 메시지 포함)·본문·반복·앞에 빈 줄 없음·뒤따르는 줄·대소문자·공백·CRLF가 다르면 실패한다. |
| GitHub 웹 편집·병합 커밋의 커미터 `noreply@github.com` | 커미터에 한해 허용 | 개인 정보가 없고 기여자가 바꿀 수 없다. 작성자 자리에는 허용하지 않는다. |
| `push`(main) 이벤트 | `github.event.before`..현재 머리의 새 커밋에 같은 검사(최초 푸시이거나 `before`를 가져올 수 없거나 조상이 아니면 전체 이력) | 병합 때 GitHub이 새로 만드는 커밋의 커미터 주소는 위 고정 주소다. 병합 후 검사는 이미 공개된 뒤라 유출을 막지 못하고 배포만 막는다. |
| 그 밖의 주소 | 실패 | 허용 목록은 위 경우로 최소로 유지한다. |

한계와 수동 확인 책임: 자동 검사 대상은 이메일 형식의 문자열뿐이다. **트레일러의 이름과 그 밖의 메타데이터(태그 주석, 브랜치 이름, PR 제목·본문)는 자동으로 검사하지 못하므로 작성자와 리뷰어가 직접 확인할 책임이 있다.** 이메일 검사는 형식 휴리스틱이라 신원 보증이 아니다.
