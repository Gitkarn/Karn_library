import asyncio
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


async def read_file(path):
    return await asyncio.to_thread(path.read_text, encoding="utf-8")


async def scan_files(paths, max_width):
    findings, errors = [], []
    for path in paths:
        try:
            text = await read_file(path)
        except UnicodeDecodeError:
            errors.append((path.name, "UTF-8 디코딩 실패"))
            continue
        except OSError:
            errors.append((path.name, "파일 읽기 실패"))
            continue
        for finding in check_lines(text.splitlines(), max_width=max_width):
            findings.append((path.name, finding.line, finding.message))
    return findings, errors


async def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        corrupt, good = root / "corrupt.md", root / "guide.md"
        corrupt.write_bytes(b"already read \n\xff")
        good.write_text("제목 \n", encoding="utf-8")
        findings, errors = await scan_files([root / "missing.md", corrupt, good], 2)

        assert findings == [
            ("guide.md", 1, "줄 끝 공백"),
            ("guide.md", 1, "줄 길이 초과 (3 > 2)"),
        ]
        assert errors == [
            ("missing.md", "파일 읽기 실패"),
            ("corrupt.md", "UTF-8 디코딩 실패"),
        ]
        print("읽기 오류:", ", ".join(name for name, _ in errors))
        print(f"후속 문서: {good.name} 위반 {len(findings)}건")


if __name__ == "__main__":
    asyncio.run(main())
