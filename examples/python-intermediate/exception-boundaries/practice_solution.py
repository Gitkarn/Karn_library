from pathlib import Path
from tempfile import TemporaryDirectory


class DocumentReadError(Exception):
    """입력 문서를 읽거나 해석할 수 없을 때 발생한다."""


def read_document(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise DocumentReadError(f"cannot read {path.name}") from error


class InvalidLimitError(ValueError):
    pass


def parse_limit(raw):
    try:
        count = int(raw)
    except ValueError as error:
        raise InvalidLimitError("limit must be an integer") from error
    if count < 0:
        raise InvalidLimitError("limit must be non-negative")
    return count


def collect_titles(paths):
    titles = []
    skipped = []
    for path in paths:
        try:
            text = read_document(path)
        except DocumentReadError:
            skipped.append(path.name)
        else:
            titles.append(text.splitlines()[0] if text else "")
    return titles, skipped


def show_titles(paths, emit):
    titles, skipped = collect_titles(paths)
    for title in titles:
        emit(title)
    return int(bool(skipped))


if __name__ == "__main__":
    try:
        parse_limit("many")
    except InvalidLimitError as error:
        print(error)
    print("limit:", parse_limit("2"))
    with TemporaryDirectory() as directory:
        root = Path(directory)
        valid = root / "valid.md"
        valid.write_text("Title\nBody\n", encoding="utf-8")
        status = show_titles([root / "missing.md", valid], print)
        print("status:", status)
