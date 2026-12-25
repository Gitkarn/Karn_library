"""mkdocs 빌드 결과(site/) HTML로 확인 퀴즈의 접이식 정답을 검사한다. `mkdocs build` 다음에 실행한다.

소스의 들여쓰기를 추측하지 않고 렌더된 결과만 본다: 각 질문 `details.question`은 비어 있지 않은
`details.success`를 정확히 하나 자식으로 가져야 하고, 퀴즈 절의 질문 수와 정답 수가 같아야 하며,
정답 마커(`??? `, `!!! `)가 코드 밖의 일반 글로 새어 나오면 안 된다(들여쓰기 실수로 정답이 노출된 경우).
대상은 lint_lessons.py의 TRACKS에 등록된 입문 강의와 C++20 심화 01~30강이다.
표준 라이브러리만 쓴다.

사용법: python scripts/check_quiz_html.py [site 폴더(기본 site)]
"""
import importlib.util
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("lint_lessons", HERE / "lint_lessons.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
MARKER = re.compile(r"(\?\?\?|!!!)\s")


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.classes, self.parent, self.kids = tag, (dict(attrs).get("class") or "").split(), parent, []

    def text(self):
        return "".join(k if isinstance(k, str) else k.text() for k in self.kids)


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("root", [], None)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n.parent and n.tag != tag:
            n = n.parent
        if n.parent:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def walk(node):
    for k in node.kids:
        if isinstance(k, Node):
            yield k
            yield from walk(k)


def outside_code_text(node):
    """코드·스크립트 밖의 글만 모은다."""
    for k in node.kids:
        if isinstance(k, str):
            yield k
        elif k.tag not in ("code", "pre", "script", "style"):
            yield from outside_code_text(k)


def check_html(html):
    """오류 문자열 목록."""
    tree = Tree()
    tree.feed(html)
    errs = []
    h2 = next((n for n in walk(tree.root) if n.tag == "h2" and n.text().startswith("확인 퀴즈")), None)
    if h2 is None:
        return ["확인 퀴즈 절(h2)이 렌더되지 않음"]
    siblings = h2.parent.kids
    section = []
    for k in siblings[siblings.index(h2) + 1:]:
        if isinstance(k, Node) and k.tag == "h2":
            break
        if isinstance(k, Node):
            section.append(k)
    nodes = [m for s in section for m in [s, *walk(s)]]
    questions = [n for n in nodes if n.tag == "details" and "question" in n.classes]
    answers = [n for n in nodes if n.tag == "details" and "success" in n.classes]
    lo, hi = lint.QUIZ_RANGE
    if not lo <= len(questions) <= hi:
        errs.append(f"렌더된 질문 {len(questions)}개 (허용 {lo}~{hi}개)")
    if len(questions) != len(answers):
        errs.append(f"질문 {len(questions)}개, 정답 {len(answers)}개: 개수가 다름")
    for n, q in enumerate(questions, 1):
        own = [k for k in q.kids if isinstance(k, Node) and k.tag == "details" and "success" in k.classes]
        if len(own) != 1:
            errs.append(f"Q{n}의 직접 자식 정답 접이식이 {len(own)}개 (정확히 1개여야 함)")
        else:
            summary = next((k.text() for k in own[0].kids if isinstance(k, Node) and k.tag == "summary"), "")
            if not own[0].text().replace(summary, "", 1).strip():
                errs.append(f"Q{n}의 정답 본문이 비어 있음")
    for a in answers:
        if not (a.parent and a.parent.tag == "details" and "question" in a.parent.classes):
            errs.append("질문 밖에 있는 정답 접이식(펼치기 전에 정답이 보임)")
    for t in outside_code_text(tree.root):
        m = MARKER.search(t)
        if m:
            errs.append(f"정답·상자 마커가 일반 글로 노출됨: {' '.join(t.split())[:lint.QUOTE_MAX]!r}")
            break
    return errs


def main():
    site = Path(sys.argv[1] if len(sys.argv) > 1 else lint.ROOT / "site")
    docs = lint.ROOT / "docs"
    lessons = [
        f.relative_to(docs)
        for lesson_dir, _ in lint.TRACKS.values()
        for f in sorted(lesson_dir.glob("*.md"))
        if f.name != "index.md"
    ]
    bad = 0
    if not lessons:
        print("FAIL 입문 검증 대상으로 등록된 강의가 없음")
        bad += 1
    lessons.extend(
        Path("programming/cpp") / name
        for name in ("types-and-initialization.md", "const-and-constexpr.md", "functions.md", "overloading.md",
                     "references.md", "pointers.md", "scope.md", "object-lifetime.md", "classes.md", "constructors.md",
                     "destructors.md", "raii.md", "copying.md", "moving.md", "smart-pointers.md", "inheritance.md", "polymorphism.md",
                     "templates.md", "concepts.md", "stl-containers.md", "iterators.md", "algorithms.md", "lambdas.md",
                     "exceptions.md", "ranges.md", "threads.md", "atomics.md", "memory-model.md",
                     "optimization.md", "profiling.md")
    )
    for lesson in lessons:
        page = site / lesson.with_suffix("") / "index.html"
        if not page.is_file():
            print(f"FAIL {page.relative_to(site)}: 빌드 결과가 없음(mkdocs build 먼저 실행)")
            bad += 1
            continue
        for e in check_html(page.read_text(encoding="utf-8")):
            print(f"FAIL {page.relative_to(site)}: {e}")
            bad += 1
    print(f"{'FAIL' if bad else 'PASS'} {len(lessons)} rendered lessons, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
