"""새 강의 템플릿(docs/meta/lesson-template.md) 검사. 옵트인: TRACKS에 등록한 트랙에만 적용한다.

검사: 제목, 핵심 한 줄, 절 순서, 퀴즈 문항 수와 정답 접이식, 본문 크기, 긴 코드 블록의 파일 포함,
포함 경로, 예제 폴더 구성, 강의 간 중복 문장. 기존 C/C++ 강의는 검사하지 않는다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# 새 템플릿을 쓰는 트랙: 강의 폴더 -> 예제 폴더. 여기에 없으면 검사하지 않는다.
TRACKS = {"python": (ROOT / "docs/programming/python", ROOT / "examples/python")}
SHARED = "snippets/lesson/"  # 모든 강의가 포함해도 되는 공통 안내 위치
MIN_KB, MAX_KB = 5, 10
MAX_INLINE_LINES = 8  # 파일 포함 없이 본문에 직접 쓸 수 있는 코드 블록의 최대 줄 수
THEORY_RANGE = (2, 4)
QUIZ_RANGE = (4, 6)
REQUIRED_EXAMPLES = ("demo.py", "demo.expected", "practice_starter.py", "practice_solution.py",
                     "practice_solution.expected", "quiz_check.py", "quiz_check.expected")
# 이 줄로 시작하는 문장은 강의마다 값이 달라도 형식이 같아 중복 검사에서 뺀다.
DUP_EXEMPT_PREFIX = ("예상 소요",)
DUP_MIN_CHARS = 30
FIXED = ["이번 강의의 목표", "먼저 예측해 보기", "이론", "예시 따라가기", "직접 해 보기",
         "확인 퀴즈", "한 장 요약", "더 읽기"]
INCLUDE = re.compile(r'^\s*--8<--\s+"([^"]+)"\s*$')


def section_key(title):
    return "이론" if re.fullmatch(r"이론 \d+\. .+", title) else title


def fences(lines):
    """(여는 줄 번호, 언어, 본문 줄 목록). 들여쓴 펜스(접이식 안)도 찾는다."""
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)\s*$", lines[i])
        if m:
            fence, lang, start, body = m.group(1), m.group(2), i, []
            i += 1
            while i < len(lines) and not re.match(rf"^\s*{fence[0]}{{{len(fence)},}}\s*$", lines[i]):
                body.append(lines[i])
                i += 1
            yield start + 1, lang, body
        i += 1


def quiz_blocks(lines):
    """각 `??? question` 블록(다음 들여쓰기 없는 줄 전까지)의 줄 목록."""
    blocks, cur = [], None
    for ln in lines:
        if re.match(r"^\?\?\? question", ln):
            cur = [ln]
            blocks.append(cur)
        elif cur is not None and ln.strip() and not ln[0].isspace():
            cur = None
        elif cur is not None:
            cur.append(ln)
    return blocks


def check(name, text, examples_dir):
    errs = []
    lines = text.splitlines()
    kb = len(text.encode()) / 1024
    if not MIN_KB <= kb <= MAX_KB:
        errs.append(f"크기 {kb:.1f}KB (허용 {MIN_KB}~{MAX_KB}KB)")
    if not lines or not re.fullmatch(r"# \d{2}\. .+", lines[0]):
        errs.append("첫 줄이 '# NN. 제목' 형식이 아님")
    heads = [(i, m.group(1).strip()) for i, ln in enumerate(lines) if (m := re.match(r"^## (.+)$", ln))]
    first_h2 = heads[0][0] if heads else len(lines)
    if not any(re.match(r"^!!! abstract", ln) for ln in lines[:first_h2]):
        errs.append("첫 절 앞에 핵심 한 줄(!!! abstract) 없음")
    keys = [section_key(t) for _, t in heads]
    theory = keys.count("이론")
    if keys != FIXED[:2] + ["이론"] * theory + FIXED[3:]:
        errs.append(f"절 순서가 템플릿과 다름: {keys}")
    elif not THEORY_RANGE[0] <= theory <= THEORY_RANGE[1]:
        errs.append(f"이론 절 {theory}개 (허용 {THEORY_RANGE[0]}~{THEORY_RANGE[1]}개)")
    blocks = quiz_blocks(lines)
    if not QUIZ_RANGE[0] <= len(blocks) <= QUIZ_RANGE[1]:
        errs.append(f"퀴즈 {len(blocks)}문항 (허용 {QUIZ_RANGE[0]}~{QUIZ_RANGE[1]}문항)")
    for n, b in enumerate(blocks, 1):
        if not any(re.match(r"^[ \t]+\?\?\? success", ln) for ln in b):
            errs.append(f"Q{n}에 접이식 정답(??? success)이 없음")
    for lineno, lang, body in fences(lines):
        if lang == "mermaid" or any("--8<--" in ln for ln in body):
            continue
        if len(body) > MAX_INLINE_LINES:
            errs.append(f"{lineno}행: {len(body)}줄 코드 블록은 examples/의 파일을 --8<--로 포함해야 함(최대 {MAX_INLINE_LINES}줄)")
    allowed = (SHARED, f"examples/{examples_dir.name}/{Path(name).stem}/")
    for i, ln in enumerate(lines, 1):
        m = INCLUDE.match(ln)
        if m and not m.group(1).startswith(allowed):
            errs.append(f"{i}행: 포함 경로는 {' 또는 '.join(allowed)} 아래여야 함")
        elif m and not (ROOT / m.group(1)).is_file():
            errs.append(f"{i}행: 포함할 파일이 없음 {m.group(1)}")
    ex = examples_dir / Path(name).stem
    for f in REQUIRED_EXAMPLES:
        if not (ex / f).is_file():
            errs.append(f"예제 파일 없음: examples/{examples_dir.name}/{ex.name}/{f}")
    return errs


def sentences(text):
    """중복 검사 대상: 코드 펜스·더 읽기 절·표·포함 줄을 뺀 줄(목록·접이식 표시 제거, 공백 정규화)."""
    lines = text.splitlines()
    skip = set()
    for lineno, _, body in fences(lines):
        skip.update(range(lineno - 1, lineno + len(body) + 1))
    in_more = False
    for i, ln in enumerate(lines):
        if ln.startswith("## "):
            in_more = ln.strip() == "## 더 읽기"
        s = re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", ln)).strip()
        if (i in skip or in_more or len(s) < DUP_MIN_CHARS or s.startswith(("|", "#", "--8<--"))
                or s.startswith(DUP_EXEMPT_PREFIX)):
            continue
        yield s


def main():
    bad = count = 0
    seen = {}
    for lesson_dir, examples_dir in TRACKS.values():
        for f in sorted(lesson_dir.glob("*.md")):
            if f.name == "index.md":
                continue
            count += 1
            rel = f.relative_to(ROOT)
            text = f.read_text(encoding="utf-8")
            for e in check(f.name, text, examples_dir):
                print(f"FAIL {rel}: {e}")
                bad += 1
            for s in sentences(text):
                if s in seen and seen[s] != rel:
                    print(f"FAIL {rel}: {seen[s].name}와 같은 문장: {s[:40]}...")
                    bad += 1
                seen.setdefault(s, rel)
    print(f"{'FAIL' if bad else 'PASS'} {count} lessons, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
