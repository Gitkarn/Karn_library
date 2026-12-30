from collections.abc import Callable
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock


def read_document(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def line_count(path: Path, *, read: Callable[[Path], str] = read_document) -> int:
    return len(read(path).splitlines())


class LineCountTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "note.md"

    def test_real_path(self) -> None:
        self.path.write_text("제목\n본문\n", encoding="utf-8")
        self.assertEqual(line_count(self.path), 2)

    def test_missing_path(self) -> None:
        with self.assertRaises(FileNotFoundError):
            line_count(self.path)

    def test_permission_error(self) -> None:
        read = Mock(side_effect=PermissionError("읽기 거부"))
        with self.assertRaises(PermissionError):
            line_count(self.path, read=read)
        read.assert_called_once_with(self.path)


def main() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LineCountTests)
    details = StringIO()
    result = unittest.TextTestRunner(stream=details).run(suite)
    if not result.wasSuccessful():
        print(details.getvalue(), end="")
        return 1
    print(f"통과: {result.testsRun}개")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
