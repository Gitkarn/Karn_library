#!/usr/bin/env python3
"""추적 파일과 커밋 메시지에서 개인·내부 정보 형태를 찾는 독립 검사 (표준 라이브러리만).

gitleaks와 별개로 동작한다. gitleaks의 기본 경로 예외(`gitleaks.toml*`, `.svg`, lock 파일 등)와 줄 안 허용 주석을 쓰지
않고, 이 스크립트에는 줄 단위·경로 단위 억제 수단이 없다. 허용은 아래 ALLOWED_* 의 정확한 항목뿐이다.

사용법:
  check_pii_patterns.py                 git ls-files 전체(이진 파일 제외)
  check_pii_patterns.py 파일...         지정한 파일만 (pre-commit)
  check_pii_patterns.py --range A..B    위에 더해 그 범위의 커밋 메시지(git log 범위식)
종료 코드: 0 통과, 1 탐지, 2 검사 자체의 오류(git 실패 등). 출력은 위치와 종류뿐이며 일치한 값은 출력하지 않는다.
"""
import os
import re
import subprocess
import sys

OCT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
SEP = r"[-. ]"
PATTERNS = {
    "이메일": re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})"),
    "사설 IPv4": re.compile(
        rf"(?<![\d.])(?:10\.{OCT}\.{OCT}\.{OCT}|172\.(?:1[6-9]|2\d|3[01])\.{OCT}\.{OCT}|192\.168\.{OCT}\.{OCT})(?!\d)"
    ),
    # 휴대전화(010 등)·지역번호·+82 형태. 구분자 없는 연속 숫자는 휴대전화 11자리만 본다.
    "전화번호": re.compile(
        rf"(?<![\w.+-])(?:(?:\+82{SEP}?|0)(?:10|1[16-9]|2|[3-6]\d){SEP}\d{{3,4}}{SEP}\d{{4}}|01[016-9]\d{{8}})(?![\w-]|\.\d)"
    ),
    # shortcut: 이름 뒤에 점과 local·internal이 붙는 코드(속성 접근)도 호스트로 읽는다. 강의 코드에서 오탐이 나면 이름을 바꾼다.
    "내부 호스트": re.compile(
        r"(?<![\w.-])[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:internal|corp|intra|intranet|local|lan|localdomain)(?![\w-])",
        re.I,
    ),
}

# 이메일 허용 목록: 정확한 문자열만. 값을 늘릴 때는 근거 주석을 함께 적는다.
ALLOWED_EMAIL = {
    "git@github.com",  # SSH 원격 주소 표기(CONTRIBUTING.md)
    "noreply@github.com",  # GitHub 웹 커밋의 커미터 고정 주소
    "noreply@anthropic.com",  # 공동 작성자 트레일러 고정 주소
}
# 예약 도메인(RFC 2606·6761)과 GitHub noreply 계열: 도메인 전체를 허용한다.
ALLOWED_DOMAIN = re.compile(
    r"(?:(?:[a-z0-9-]+\.)*example\.(?:com|org|net)|(?:[a-z0-9-]+\.)*(?:test|example|invalid|localhost)|users\.noreply\.github\.com)",
    re.I,
)
# Dependabot이 커밋 메시지 끝에 붙이는 트레일러(와 이를 적어 둔 문서·워크플로의 줄). 줄 안의 이 문자열만 뺀다.
# 주소 리터럴을 나눠 쓴다: .gitleaks.toml의 경로 예외(세 파일)를 이 스크립트까지 늘리지 않기 위해서다.
DEPENDABOT_TRAILER = "Signed-off-by: dependabot[bot] <support@" + "github.com>"


def scan_text(text):
    """(줄 번호, 종류) 목록."""
    hits = []
    for n, line in enumerate(text.split("\n"), 1):
        line = line.replace(DEPENDABOT_TRAILER, "")
        for kind, rx in PATTERNS.items():
            for m in rx.finditer(line):
                if kind == "이메일" and (m.group(0).lower() in ALLOWED_EMAIL or ALLOWED_DOMAIN.fullmatch(m.group(1))):
                    continue
                hits.append((n, kind))
    return hits


def git(*args):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True)
    if r.returncode:
        print("check_pii_patterns: git 명령이 실패했습니다", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def main(argv):
    rng = None
    if argv[:1] == ["--range"]:
        rng, argv = argv[1], argv[2:]
    files = argv or [os.fsdecode(p) for p in git("ls-files", "-z").split(b"\0") if p]
    bad = 0
    for path in files:
        if os.path.islink(path) or not os.path.isfile(path):
            continue  # 링크는 대상이 아니라 링크 자체만 추적된다. 링크 정책은 check_data_files.py가 맡는다
        data = open(path, "rb").read()
        if b"\0" in data:
            continue  # 이진 파일은 check_data_files.py가 별도로 막는다
        for n, kind in scan_text(data.decode("utf-8", "replace")):
            print(f"{path}:{n}: {kind} 형태")
            bad = 1
    if rng:
        for h in git("log", "--format=%H", rng).decode().split():
            for n, kind in scan_text(git("show", "-s", "--format=%B", h).decode("utf-8", "replace")):
                print(f"커밋 {h[:12]} 메시지 {n}번째 줄: {kind} 형태")
                bad = 1
    if bad:
        print("check_pii_patterns: 위 위치를 고치세요. 억제 표기는 없으며 허용은 스크립트의 정확한 목록뿐입니다 (CONTRIBUTING.md)")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
