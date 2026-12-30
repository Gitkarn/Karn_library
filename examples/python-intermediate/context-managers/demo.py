from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


@contextmanager
def open_document(path):
    document = path.open(encoding="utf-8")
    try:
        yield document
    finally:
        document.close()


class MissingTitleError(ValueError):
    pass


def require_title(lines):
    title = next(lines, "").strip()
    if not title:
        raise MissingTitleError("missing title")
    return title


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "draft.md"
        path.write_text("Title\n", encoding="utf-8")
        with open_document(path) as document:
            print("title:", require_title(document))
        print("closed after success:", document.closed)

        path.write_text("\n", encoding="utf-8")
        try:
            with open_document(path) as document:
                require_title(document)
        except MissingTitleError as error:
            print("recovered:", error)
        print("closed after failure:", document.closed)


if __name__ == "__main__":
    main()
