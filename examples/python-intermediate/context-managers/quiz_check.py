from contextlib import ExitStack
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

# 격리 모드에서도 같은 폴더의 예제를 파일 경로로 불러온다.
here = Path(__file__).resolve().parent
demo = run_path(str(here / "demo.py"))
MissingTitleError = demo["MissingTitleError"]
open_document = demo["open_document"]
require_title = demo["require_title"]
practice_solution = run_path(str(here / "practice_solution.py"))
first_title = practice_solution["first_title"]
read_titles = practice_solution["read_titles"]
title_or_placeholder = practice_solution["title_or_placeholder"]


def main():
    with TemporaryDirectory() as directory:
        valid = Path(directory) / "valid.md"
        blank = Path(directory) / "blank.md"
        missing = Path(directory) / "missing.md"
        invalid = Path(directory) / "invalid.md"
        valid.write_text("Title\n", encoding="utf-8")
        blank.write_text("", encoding="utf-8")
        invalid.write_bytes(b"\xff")

        with open_document(valid) as document:
            assert not document.closed
            assert require_title(document) == "Title"
        assert document.closed

        try:
            with open_document(blank) as document:
                require_title(document)
        except MissingTitleError as error:
            assert str(error) == "missing title"
            assert document.closed
        else:
            raise AssertionError("expected missing title")

        released = []
        try:
            with ExitStack() as stack:
                document = stack.enter_context(open_document(valid))
                stack.callback(released.append, "first")
                stack.callback(released.append, "last")
                stack.enter_context(open_document(missing))
        except FileNotFoundError:
            assert document.closed
            assert released == ["last", "first"]
        else:
            raise AssertionError("expected missing file")

        assert first_title(valid) == "Title"
        assert read_titles([valid, valid]) == ["Title", "Title"]
        assert read_titles([]) == []
        assert title_or_placeholder(blank) == "(untitled)"
        for path, error_type in [
            (missing, FileNotFoundError),
            (invalid, UnicodeDecodeError),
        ]:
            try:
                title_or_placeholder(path)
            except error_type:
                pass
            else:
                raise AssertionError("unreadable document must propagate")
    print("context manager checks passed")


if __name__ == "__main__":
    main()
