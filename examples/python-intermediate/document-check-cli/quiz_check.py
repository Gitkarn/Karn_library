from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

folder = Path(__file__).resolve().parent
run_case = runpy.run_path(str(folder / "demo.py"))["run_case"]
check = unittest.TestCase()

with TemporaryDirectory() as directory:
    root = Path(directory)
    # 입력 순서와 1부터 시작하는 줄 번호를 유지한다.
    (root / "z.md").write_text("와이드\n", encoding="utf-8")
    (root / "a.md").write_text("\n끝 ", encoding="utf-8")
    ordered = run_case(root, "--max-width", "2", "z.md", "a.md")
    check.assertEqual((ordered.returncode, ordered.stdout, ordered.stderr), (
        1, "'z.md':1: 줄 길이 초과 (3 > 2)\n'a.md':2: 줄 끝 공백\n"
        "문서 2개, 위반 2건, 읽기 오류 0건\n", "",
    ))

    duplicate = run_case(root, "-", "-")
    check.assertEqual((duplicate.returncode, duplicate.stdout), (2, ""))
    check.assertIn("표준 입력(-)은 한 번만 지정하세요", duplicate.stderr)

    help_text = run_case(root, "--help")
    check.assertEqual((help_text.returncode, help_text.stderr), (0, ""))
    check.assertIn("--max-width", help_text.stdout)

for paths in ([], ["-"]):
    stdin = subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(folder / "doccheck.py"), *paths],
        input=b"line \n",
        capture_output=True,
        timeout=3,
    )
    check.assertEqual((stdin.returncode, stdin.stdout.decode("utf-8"), stdin.stderr), (
        1, "<stdin>:1: 줄 끝 공백\n문서 1개, 위반 1건, 읽기 오류 0건\n", b"",
    ))
print("CLI 계약 확인")
