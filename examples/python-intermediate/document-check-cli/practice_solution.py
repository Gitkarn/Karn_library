from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest

# 격리 실행에서도 데모의 subprocess 설정을 그대로 사용한다.
run_case = runpy.run_path(str(Path(__file__).with_name("demo.py")))["run_case"]


def main() -> None:
    check = unittest.TestCase()
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "ok.md").write_bytes(b"abcd\r\nxy\r\n")
        clean = run_case(root, "--max-width", "4", "ok.md")
        check.assertEqual((clean.returncode, clean.stdout, clean.stderr), (
            0, "문서 1개, 위반 0건, 읽기 오류 0건\n", "",
        ))

        (root / "bad.md").write_text("abcd\nabcd\t\n", encoding="utf-8")
        findings = "'bad.md':2: 줄 끝 공백\n'bad.md':2: 줄 길이 초과 (5 > 4)\n"
        violation = run_case(root, "--max-width", "4", "bad.md")
        check.assertEqual((violation.returncode, violation.stdout, violation.stderr), (
            1, findings + "문서 1개, 위반 2건, 읽기 오류 0건\n", "",
        ))

        mixed = run_case(root, "--max-width", "4", "missing.md", "bad.md")
        check.assertEqual((mixed.returncode, mixed.stdout, mixed.stderr), (
            2, findings + "문서 2개, 위반 2건, 읽기 오류 1건\n", "'missing.md': 파일 읽기 실패\n",
        ))
    print("통합 실습 통과")


if __name__ == "__main__":
    main()
