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

    # 실습 1. 실제 UTF-8 파일에서 첫 줄을 읽는다.
    # 실습 2. 빈 파일에서 ValueError가 발생하는지 확인한다.
    # 실습 3. 대역으로 읽기 실패와 호출 인자를 확인한다.


if __name__ == "__main__":
    print("TitleTests에 테스트 세 개를 추가하세요.")
