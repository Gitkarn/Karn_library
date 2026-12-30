from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import cache
from multiprocessing import get_context
from pathlib import Path
from pickle import dumps
from runpy import run_path
from tempfile import TemporaryDirectory


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"


@cache
def load_rule():
    return run_path(str(CLI))["check_lines"]


def inspect_text(text, max_width):
    return [(item.line, item.message) for item in load_rule()(text.splitlines(), max_width=max_width)]


def inspect_batch(paths, max_width):
    paths = tuple(paths)
    findings, errors = [], []
    with (
        ThreadPoolExecutor(max_workers=2) as readers,
        ProcessPoolExecutor(max_workers=2, mp_context=get_context("spawn")) as checkers,
    ):
        reads = [readers.submit(path.read_text, encoding="utf-8") for path in paths]
        checks = []
        for path, read in zip(paths, reads, strict=True):
            try:
                text = read.result()
            except UnicodeDecodeError:
                errors.append((path.name, "UTF-8 디코딩 실패"))
            except OSError:
                errors.append((path.name, "파일 읽기 실패"))
            else:
                checks.append((path.name, checkers.submit(inspect_text, text, max_width)))
        for name, check in checks:
            findings.extend((name, line, message) for line, message in check.result())
    return findings, errors


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        corrupt, good = root / "corrupt.md", root / "guide.md"
        corrupt.write_bytes(b"\xff")
        good.write_text("제목 \n", encoding="utf-8")
        findings, errors = inspect_batch([root / "missing.md", corrupt, good], 2)

    assert errors == [
        ("missing.md", "파일 읽기 실패"),
        ("corrupt.md", "UTF-8 디코딩 실패"),
    ]
    assert findings == [
        ("guide.md", 1, "줄 끝 공백"),
        ("guide.md", 1, "줄 길이 초과 (3 > 2)"),
    ]
    small = ("제목 \n", 2)
    large = (small[0] * 100, small[1])
    assert len(dumps(small, protocol=4)) < len(dumps(large, protocol=4))
    print("읽기 오류 2건 뒤 후속 문서 위반 2건")
    print("같은 직렬화 형식에서 큰 입력의 전달 데이터가 더 큼")


if __name__ == "__main__":
    main()
