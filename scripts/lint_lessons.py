"""새 강의 템플릿(docs/meta/lesson-template.md) 검사. 옵트인: TRACKS에 등록한 트랙에만 적용한다.

검사: 제목, 핵심 한 줄, 절 순서, 이론 절의 흔한 오해 상자, 확인 퀴즈 절 안의 문항 수와 정답 본문,
본문 크기, 긴 코드 블록의 파일 포함, 포함 경로(정규화·심볼릭 링크 해석 후 허용 폴더 안인지), 예제 폴더 구성, 강의 간 중복 문장.
기존 C/C++ 강의는 검사하지 않는다. 진단은 `파일:행: 내용` 형식으로 짧게 출력한다.

Markdown 해석의 한계(템플릿 문서에도 적음): 제목은 줄 머리의 `## `(ATX) 형식만, 코드 펜스는
`` ` ``` 또는 `~~~`로 여는 줄(속성은 무시)과 같은 문자로 닫는 줄만 인식한다. 펜스 안의 줄은 제목·퀴즈·중복 검사에서 뺀다.
"""
import os
import re
import sys
from pathlib import Path

try:  # 렌더러(pymdownx.snippets)와 같은 정규식으로 포함 줄을 해석한다.
    from pymdownx.snippets import SnippetPreprocessor as _Snippets
except ImportError:
    sys.exit("pymdown-extensions가 필요합니다: pip install -r requirements.txt")
RE_INCLUDE_LINE, RE_INCLUDE_FILE = _Snippets.RE_ALL_SNIPPETS, _Snippets.RE_SNIPPET_FILE

ROOT = Path(__file__).resolve().parents[1]
# 새 템플릿을 쓰는 트랙: 강의 폴더 -> 예제 폴더. 여기에 없으면 검사하지 않는다.
TRACKS = {"python": (ROOT / "docs/programming/python", ROOT / "examples/python"),
          "python-intermediate": (ROOT / "docs/programming/python-intermediate", ROOT / "examples/python-intermediate"),
          "python-advanced": (ROOT / "docs/programming/python-advanced", ROOT / "examples/python-advanced"),
          "rust": (ROOT / "docs/programming/rust", ROOT / "examples/rust"),
          "rust-intermediate": (ROOT / "docs/programming/rust-intermediate", ROOT / "examples/rust-intermediate"),
          "rust-advanced": (ROOT / "docs/programming/rust-advanced", ROOT / "examples/rust-advanced"),
          "data-structures": (ROOT / "docs/programming/data-structures", ROOT / "examples/data-structures"),
          "algorithms": (ROOT / "docs/programming/algorithms", ROOT / "examples/algorithms"),
          "data-science": (ROOT / "docs/programming/data-science", ROOT / "examples/data-science"),
          "c-basics": (ROOT / "docs/programming/c-basics", ROOT / "examples/c-basics"),
          "cpp-basics": (ROOT / "docs/programming/cpp-basics", ROOT / "examples/cpp-basics")}
SOURCE_EXT = {"python": "py", "python-intermediate": "py", "python-advanced": "py",
              "rust": "rs", "rust-intermediate": "rs", "rust-advanced": "rs",
              "data-structures": "py", "algorithms": "py", "data-science": "py", "c-basics": "c", "cpp-basics": "cpp"}  # 트랙의 예제 소스 확장자
MIN_KB, MAX_KB = 5, 10
MAX_READ_BYTES = 200 * 1024  # 이보다 큰 파일은 읽지 않고 크기 오류만 보고한다
MAX_INLINE_LINES = 8  # 파일 포함 없이 본문에 직접 쓸 수 있는 코드 블록의 최대 줄 수
THEORY_RANGE = (2, 4)
QUIZ_RANGE = (4, 6)
MIN_ANSWER_CHARS = 5  # 정답 본문(공백 제외)의 최소 글자 수
REQUIRED_EXAMPLES = ("demo.{ext}", "demo.expected", "practice_starter.{ext}", "practice_solution.{ext}",
                     "practice_solution.expected", "quiz_check.{ext}", "quiz_check.expected")
REQUIRED_CARGO_FILES = {
    "testing-and-documentation": ("Cargo.toml", "Cargo.lock", "src/lib.rs", "tests/public_api.rs"),
    "word-frequency-cli": ("Cargo.toml", "Cargo.lock", "src/lib.rs", "src/main.rs", "tests/cli.rs",
                           "fixtures/sample.csv", "fixtures/sample.expected"),
}
# 이 줄로 시작하는 문장은 강의마다 값이 달라도 형식이 같아 중복 검사에서 뺀다.
DUP_EXEMPT_PREFIX = ("예상 소요",)
DUP_MIN_CHARS = 30  # 중복 검사 단위: 물리적 한 줄(목록 표시를 떼고 공백을 정리한 뒤 이 글자 수 이상)
FIXED = ["이번 강의의 목표", "먼저 예측해 보기", "이론", "예시 따라가기", "직접 해 보기",
         "확인 퀴즈", "한 장 요약", "더 읽기"]
MAX_INCLUDED_BYTES = 1024 * 1024
QUOTE_MAX = 80  # 진단에 인용하는 제목·경로의 최대 글자 수


def q(text):
    """진단에 넣을 제목·경로 인용을 QUOTE_MAX자로 자른다."""
    return text if len(text) <= QUOTE_MAX else text[:QUOTE_MAX] + "…"


def section_key(title):
    return "이론" if re.fullmatch(r"이론 \d+\. .+", title) else title


def fence_spans(lines):
    """코드 펜스 목록 (여는 줄 인덱스, 닫는 줄 인덱스, 언어, 본문 줄). 들여쓴 펜스(접이식 안)와 속성 붙은 펜스도 찾는다."""
    spans, i = [], 0
    while i < len(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})(.*)$", lines[i])
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            ch, n = m.group(1)[0], len(m.group(1))
            lang = (m.group(2).split() or [""])[0].lstrip("{.").rstrip("}")
            j = i + 1
            while j < len(lines) and not re.match(rf"^\s*{ch}{{{n},}}\s*$", lines[j]):
                j += 1
            spans.append((i, j, lang, lines[i + 1:j]))
            i = j + 1
        else:
            i += 1
    return spans


def fenced_lines(lines):
    return {k for a, b, _, _ in fence_spans(lines) for k in range(a, min(b, len(lines) - 1) + 1)}


def indent(ln):
    return len(ln) - len(ln.lstrip())


def include_lines(lines):
    """(줄 인덱스, 경로 문자열 또는 None) : 렌더러가 포함으로 처리할 줄. None은 블록형(-8<-) 또는 해석할 수 없는 줄."""
    for i, ln in enumerate(lines):
        m = RE_INCLUDE_LINE.match(ln)
        if m and m.group("escape"):
            continue  # ;--8<-- 는 이스케이프된 일반 글
        if m and m.group("inline_marker"):
            yield i, m.group("snippet")[1:-1].strip()
        elif m or re.match(r"^\s*-+8<-", ln):
            yield i, None


def check_include_path(raw, allowed):
    """포함 경로 하나를 검사한다. 오류 문자열 또는 None. allowed는 허용 폴더(Path) 목록."""
    if raw is None:
        return "블록형(-8<-) 또는 해석할 수 없는 포함 줄은 허용하지 않음(한 줄에 --8<-- \"경로\" 형식만)"
    if raw.startswith(";"):
        return None  # 렌더러가 주석으로 무시한다
    m = RE_INCLUDE_FILE.match(raw)
    path = m.group(1).strip() if m else ""  # 줄 범위(:3:9)와 구역(:이름) 지정은 떼고 파일만 검사한다
    if not path:
        return "포함 경로가 비어 있음"
    if re.match(r"(?i)https?://", path):
        return "URL 포함은 허용하지 않음"
    if os.path.isabs(path) or ".." in Path(path).parts or "\x00" in path:
        return f"절대 경로와 .. 는 허용하지 않음: {q(path)}"
    full = os.path.join(ROOT, path)
    for d in allowed:
        if os.path.realpath(d) != str(d):  # 허용 폴더 자체가 심볼릭 링크면 경계가 무의미하다
            continue
        if os.path.commonpath([os.path.realpath(full), str(d)]) == str(d) and os.path.commonpath([os.path.normpath(full), str(d)]) == str(d):
            break
    else:
        return f"포함 경로는 {' 또는 '.join(str(d.relative_to(ROOT)) + '/' for d in allowed)} 아래의 실제 파일이어야 함: {q(path)}"
    if not os.path.isfile(full):
        return f"포함할 파일이 없음: {q(path)}"
    if os.path.getsize(full) > MAX_INCLUDED_BYTES:
        return f"포함할 파일이 너무 큼: {q(path)}"
    try:
        nested = list(include_lines(Path(full).read_text(encoding="utf-8").splitlines()))
    except UnicodeDecodeError:
        return f"포함할 파일이 UTF-8이 아님: {q(path)}"
    if nested:
        return f"포함된 파일 안의 중첩 포함은 허용하지 않음: {q(path)}"
    return None


def check_includes(lines, allowed):
    return [(i + 1, e) for i, raw in include_lines(lines) if (e := check_include_path(raw, allowed))]


def check_quiz(lines, start, end, skip):
    """확인 퀴즈 절(start:end) 안의 문항만 센다. (줄 번호, 메시지) 목록."""
    errs, questions = [], [i for i in range(start, end)
                           if i not in skip and re.match(r'^\?\?\? question[ \t]+".+"[ \t]*$', lines[i])]
    if not QUIZ_RANGE[0] <= len(questions) <= QUIZ_RANGE[1]:
        errs.append((start + 1, f"확인 퀴즈 절의 문항 {len(questions)}개 (허용 {QUIZ_RANGE[0]}~{QUIZ_RANGE[1]}개)"))
    for n, q in enumerate(questions, 1):
        stop = end
        for k in range(q + 1, end):
            if lines[k].strip() and not lines[k][0].isspace() and k not in skip:
                stop = k
                break
        ok = False
        for k in range(q + 1, stop):
            m = re.match(r"^([ \t]+)\?\?\? success", lines[k])
            if m and k not in skip:
                body = []
                for t in range(k + 1, stop):
                    if lines[t].strip() and indent(lines[t]) <= indent(lines[k]):
                        break
                    body.append(lines[t].strip())
                ok = len("".join(body).replace(" ", "")) >= MIN_ANSWER_CHARS
                break
        if not ok:
            errs.append((q + 1, f"Q{n}에 비어 있지 않은 접이식 정답(들여쓴 ??? success 본문)이 없음"))
    return errs


def check(name, text, examples_dir):
    """(줄 번호 또는 0, 메시지) 목록."""
    errs = []
    lines = text.splitlines()
    skip = fenced_lines(lines)
    kb = len(text.encode()) / 1024
    if not MIN_KB <= kb <= MAX_KB:
        errs.append((0, f"크기 {kb:.1f}KB (허용 {MIN_KB}~{MAX_KB}KB)"))
    if not lines or not re.fullmatch(r"# \d{2}\. .+", lines[0]):
        errs.append((1, "첫 줄이 '# NN. 제목' 형식이 아님"))
    heads = [(i, m.group(1).strip()) for i, ln in enumerate(lines)
             if i not in skip and (m := re.match(r"^## (.+)$", ln))]
    first_h2 = heads[0][0] if heads else len(lines)
    if not any(re.match(r"^!!! abstract", ln) for i, ln in enumerate(lines[:first_h2]) if i not in skip):
        errs.append((1, "첫 절 앞에 핵심 한 줄(!!! abstract) 없음"))
    keys = [section_key(t) for _, t in heads]
    theory = keys.count("이론")
    want = FIXED[:2] + ["이론"] * theory + FIXED[3:]
    if keys != want:
        # 첫 불일치만 보고한다.
        k = next((k for k in range(min(len(keys), len(want))) if keys[k] != want[k]), min(len(keys), len(want)))
        if k < len(keys):
            errs.append((heads[k][0] + 1, f"절 순서: {k + 1}번째 절은 '{want[k] if k < len(want) else '(없음)'}'이어야 하는데 '{q(heads[k][1])}'"))
        else:
            errs.append((0, f"절이 모자람: '{want[k]}' 없음"))
    elif not THEORY_RANGE[0] <= theory <= THEORY_RANGE[1]:
        errs.append((0, f"이론 절 {theory}개 (허용 {THEORY_RANGE[0]}~{THEORY_RANGE[1]}개)"))
    bounds = [h[0] for h in heads] + [len(lines)]
    qrange = (len(lines), len(lines))  # 확인 퀴즈 절의 (제목 줄, 다음 절 줄)
    for n, (idx, title) in enumerate(heads):
        sec_lines = [k for k in range(idx, bounds[n + 1]) if k not in skip]
        if section_key(title) == "이론" and not any(re.match(r"^!!! warning", lines[k]) for k in sec_lines):
            errs.append((idx + 1, "이론 절에 흔한 오해 상자(!!! warning)가 없음"))
        if title == "확인 퀴즈":
            errs += check_quiz(lines, idx + 1, bounds[n + 1], skip)
            qrange = (idx, bounds[n + 1])
    for i, ln in enumerate(lines):
        if i not in skip and re.match(r"^\s*\?\?\? question", ln) and not qrange[0] < i < qrange[1]:
            errs.append((i + 1, "퀴즈 문항이 확인 퀴즈 절 밖에 있음"))
    inc = {i for i, _ in include_lines(lines)}
    for a, _, lang, body in fence_spans(lines):
        if lang == "mermaid":
            continue
        has_inc = [k for k in range(a + 1, a + 1 + len(body)) if k in inc]
        if has_inc:  # 포함이 있는 블록에는 포함 줄만 둔다(다른 코드가 섞이면 줄 수 제한을 우회한다)
            if len([ln for ln in body if ln.strip()]) != len(has_inc):
                errs.append((a + 1, "파일을 포함하는 코드 블록에는 --8<-- 줄만 둘 수 있음"))
        elif len(body) > MAX_INLINE_LINES:
            errs.append((a + 1, f"{len(body)}줄 코드 블록은 examples/의 파일을 --8<--로 포함해야 함(최대 {MAX_INLINE_LINES}줄)"))
    errs += check_includes(lines, [ROOT / "snippets/lesson", examples_dir / Path(name).stem])
    ex = examples_dir / Path(name).stem
    cargo_files = REQUIRED_CARGO_FILES.get(ex.name) if examples_dir.name == "rust-intermediate" else None
    required = cargo_files or (r.format(ext=SOURCE_EXT[examples_dir.name]) for r in REQUIRED_EXAMPLES)
    for f in required:
        if not (ex / f).is_file():
            errs.append((0, f"예제 파일 없음: examples/{examples_dir.name}/{ex.name}/{f}"))
    return errs


def sentences(text):
    """중복 검사 대상 (줄 번호, 문장): 코드 펜스·더 읽기 절·표·제목·포함 줄을 뺀 물리적 줄(목록 표시 제거, 공백 정규화)."""
    lines = text.splitlines()
    skip = fenced_lines(lines)
    in_more = False
    for i, ln in enumerate(lines):
        if i in skip:
            continue
        if ln.startswith("## "):
            in_more = ln.strip() == "## 더 읽기"
        s = re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", ln)).strip()
        if (in_more or len(s) < DUP_MIN_CHARS or s.startswith(("|", "#", "--8<--"))
                or s.startswith(DUP_EXEMPT_PREFIX)):
            continue
        yield i + 1, s


def lesson_files(lesson_dir):
    # 준비 실습은 개요와 별도로 제공하는 Cargo 실습이며 번호가 붙은 강의가 아니다.
    preparation = ROOT / "docs/programming/rust-intermediate/preparation.md"
    return [f for f in sorted(lesson_dir.glob("*.md"))
            if f.name != "index.md" and f != preparation]


def main():
    bad = count = 0
    seen = {}

    def fail(rel, line, msg):
        nonlocal bad
        print(f"FAIL {rel}:{line}: {msg}" if line else f"FAIL {rel}: {msg}")
        bad += 1

    def read_limited(f, fail):
        """크기 상한을 넘거나 UTF-8이 아니면 파일별 오류를 내고 None."""
        if f.stat().st_size > MAX_READ_BYTES:
            fail(f.relative_to(ROOT), 0, f"크기 {f.stat().st_size // 1024}KB (읽기 상한 {MAX_READ_BYTES // 1024}KB), 읽지 않음")
            return None
        try:
            return f.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            fail(f.relative_to(ROOT), 0, f"UTF-8이 아님 (바이트 {e.start})")
            return None

    for track, (lesson_dir, examples_dir) in TRACKS.items():
        files = lesson_files(lesson_dir)
        index = lesson_dir / "index.md"
        if index.is_file():  # 트랙 index도 포함은 공통 안내 폴더에서만
            text = read_limited(index, fail)
            for line, msg in check_includes((text or "").splitlines(), [ROOT / "snippets/lesson"]):
                fail(index.relative_to(ROOT), line, msg)
        if not files:
            fail(lesson_dir.relative_to(ROOT), 0, f"등록된 트랙 '{track}'에 강의가 하나도 없음")
        for f in files:
            count += 1
            rel = f.relative_to(ROOT)
            text = read_limited(f, fail)
            if text is None:
                continue
            for line, msg in check(f.name, text, examples_dir):
                fail(rel, line, msg)
            for line, s in sentences(text):
                if s in seen and seen[s][0] != rel:
                    fail(rel, line, f"{seen[s][0].name}:{seen[s][1]}와 같은 문장 '{q(s[:20])}…'")
                seen.setdefault(s, (rel, line))
    print(f"{'FAIL' if bad else 'PASS'} {count} lessons, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
