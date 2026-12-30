from pathlib import Path
from tempfile import TemporaryDirectory


class DocumentReadError(Exception):
    """입력 문서를 읽거나 해석할 수 없을 때 발생한다."""


def read_document(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise DocumentReadError(f"cannot read {path.name}") from error


def run_checks(paths, report):
    failed = False
    for path in paths:
        try:
            text = read_document(path)
        except DocumentReadError as error:
            report(f"skipped: {error}")
            failed = True
        else:
            report(f"{path.name}: {len(text.splitlines())} line(s)")
    return 1 if failed else 0


def main():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        broken = root / "broken.md"
        broken.write_bytes(b"\xff")
        valid = root / "valid.md"
        valid.write_text("Title\n", encoding="utf-8")

        try:
            read_document(broken)
        except DocumentReadError as error:
            print("cause:", type(error.__cause__).__name__)

        status = run_checks([root / "missing.md", broken, valid], print)
        print("status:", status)


if __name__ == "__main__":
    main()
