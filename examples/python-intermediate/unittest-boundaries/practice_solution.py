from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock


def read_title(path: Path, *, read=Path.read_text) -> str:
    lines = read(path, encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("제목이 없습니다")
    return lines[0]


class TitleTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "article.md"

    def test_first_line(self) -> None:
        self.path.write_text("첫 줄\n두 번째 줄\n", encoding="utf-8")
        self.assertEqual(read_title(self.path), "첫 줄")

    def test_empty_document(self) -> None:
        self.path.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "^제목이 없습니다$"):
            read_title(self.path)

    def test_read_error(self) -> None:
        read = Mock(side_effect=OSError("읽기 실패"))
        with self.assertRaises(OSError):
            read_title(self.path, read=read)
        read.assert_called_once_with(self.path, encoding="utf-8")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TitleTests)
    details = StringIO()
    result = unittest.TextTestRunner(stream=details).run(suite)
    if not result.wasSuccessful():
        print(details.getvalue(), end="")
        raise SystemExit(1)
    print(f"통과: {result.testsRun}개")
