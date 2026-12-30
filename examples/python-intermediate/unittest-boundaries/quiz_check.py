from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

# -I에서도 형제 파일의 함수를 재사용하되 진입점은 실행하지 않는다.
example = runpy.run_path(str(Path(__file__).with_name("demo.py")))
line_count = example["line_count"]
check = unittest.TestCase()

with TemporaryDirectory() as directory:
    path = Path(directory) / "note.md"
    path.write_text("", encoding="utf-8")
    check.assertEqual(line_count(path), 0)
    path.write_text("첫 줄\n끝 줄", encoding="utf-8")
    check.assertEqual(line_count(path), 2)

    read = Mock(return_value="대역의 결과\n")
    check.assertEqual(line_count(path, read=read), 1)
    read.assert_called_once_with(path)

    read = Mock(side_effect=PermissionError("읽기 거부"))
    with check.assertRaises(PermissionError):
        line_count(path, read=read)
    read.assert_called_once_with(path)

check.assertFalse(path.exists())
with check.assertRaises(FileNotFoundError):
    line_count(path)
print("테스트 경계 확인")
