from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

# 격리 모드에서도 같은 폴더의 예제를 파일 경로로 불러온다.
here = Path(__file__).resolve().parent
demo = run_path(str(here / "demo.py"))
DocumentReadError = demo["DocumentReadError"]
read_document = demo["read_document"]
run_checks = demo["run_checks"]
practice_solution = run_path(str(here / "practice_solution.py"))
InvalidLimitError = practice_solution["InvalidLimitError"]
collect_titles = practice_solution["collect_titles"]
parse_limit = practice_solution["parse_limit"]
show_titles = practice_solution["show_titles"]


def broken_report(message):
    raise OSError("output unavailable")


def main():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        missing = root / "missing.md"
        invalid = root / "invalid.md"
        invalid.write_bytes(b"\xff")
        valid = root / "valid.md"
        valid.write_text("Title\n", encoding="utf-8")
        empty = root / "empty.md"
        empty.write_text("", encoding="utf-8")

        for path, cause_type in [
            (missing, FileNotFoundError),
            (invalid, UnicodeDecodeError),
        ]:
            try:
                read_document(path)
            except DocumentReadError as error:
                assert isinstance(error.__cause__, cause_type)
            else:
                raise AssertionError("expected DocumentReadError")

        messages = []
        assert run_checks([missing, invalid, valid], messages.append) == 1
        assert messages == [
            "skipped: cannot read missing.md",
            "skipped: cannot read invalid.md",
            "valid.md: 1 line(s)",
        ]
        assert run_checks([valid], messages.append) == 0
        assert collect_titles([missing, valid, empty]) == (["Title", ""], ["missing.md"])
        assert show_titles([valid], messages.append) == 0
        assert show_titles([missing, valid], messages.append) == 1

        for check in (run_checks, show_titles):
            try:
                check([valid], broken_report)
            except OSError as error:
                assert str(error) == "output unavailable"
            else:
                raise AssertionError("output failure must propagate")

    for raw, cause_type in [("many", ValueError), ("-1", type(None))]:
        try:
            parse_limit(raw)
        except InvalidLimitError as error:
            assert isinstance(error.__cause__, cause_type)
        else:
            raise AssertionError("expected InvalidLimitError")
    assert parse_limit("2") == 2
    print("exception boundary checks passed")


if __name__ == "__main__":
    main()
