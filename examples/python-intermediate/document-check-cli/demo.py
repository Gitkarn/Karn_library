from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CLI = Path(__file__).resolve().with_name("doccheck.py")


def run_case(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(CLI), *args],
        cwd=root,
        capture_output=True,
        encoding="utf-8",
        timeout=3,
    )


def main() -> None:
    check = unittest.TestCase()
    summary = "문서 1개, 위반 {}건, 읽기 오류 {}건\n"
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "ok.md").write_text("# 제목\n", encoding="utf-8")
        (root / "bad.md").write_text("긴 문장 \n", encoding="utf-8")
        (root / "bytes.md").write_bytes(b"ok \n\xff\n")

        clean = run_case(root, "ok.md")
        check.assertEqual((clean.returncode, clean.stdout, clean.stderr), (0, summary.format(0, 0), ""))
        violation = run_case(root, "--max-width", "4", "bad.md")
        check.assertEqual(
            (violation.returncode, violation.stdout, violation.stderr),
            (1, "'bad.md':1: 줄 끝 공백\n'bad.md':1: 줄 길이 초과 (5 > 4)\n" + summary.format(2, 0), ""),
        )
        missing = run_case(root, "missing.md")
        check.assertEqual(
            (missing.returncode, missing.stdout, missing.stderr),
            (2, summary.format(0, 1), "'missing.md': 파일 읽기 실패\n"),
        )
        invalid = run_case(root, "bytes.md")
        check.assertEqual(
            (invalid.returncode, invalid.stdout, invalid.stderr),
            (2, summary.format(0, 1), "'bytes.md': UTF-8 디코딩 실패\n"),
        )
        arguments = run_case(root, "--max-width", "0", "ok.md")
        check.assertEqual((arguments.returncode, arguments.stdout), (2, ""))
        check.assertTrue(arguments.stderr.startswith("usage: doccheck "))
        check.assertTrue(arguments.stderr.endswith("doccheck: error: --max-width에는 양의 정수가 필요합니다\n"))

    for name, result in (
        ("정상", clean), ("위반", violation), ("파일 오류", missing),
        ("UTF-8 오류", invalid), ("인자 오류", arguments),
    ):
        print(f"{name}: 종료 {result.returncode}")
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(f"stderr: {result.stderr.splitlines()[-1]}")


if __name__ == "__main__":
    main()
