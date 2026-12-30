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
    with TemporaryDirectory() as directory:
        root = Path(directory)
        # 실습 1. CRLF와 한도 경계에 맞춘 문서를 준비하고 실행한다.
        # 실습 2. 줄의 규칙 위반 두 건을 순서대로 확인한다.
        # 실습 3. 누락된 파일 뒤의 문서도 끝까지 검사하는지 확인한다.


if __name__ == "__main__":
    main()
