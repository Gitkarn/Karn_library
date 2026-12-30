from contextlib import ExitStack, contextmanager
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


def first_title(path):
    with open_document(path) as document:
        return require_title(document)


def read_titles(paths):
    with ExitStack() as stack:
        documents = [stack.enter_context(open_document(path)) for path in paths]
        return [require_title(document) for document in documents]


def title_or_placeholder(path):
    try:
        return first_title(path)
    except MissingTitleError:
        return "(untitled)"


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        first = Path(directory) / "first.md"
        second = Path(directory) / "second.md"
        first.write_text("First\n", encoding="utf-8")
        second.write_text("Second\n", encoding="utf-8")
        print(first_title(first))
        print(read_titles([first, second]))
        second.write_text("", encoding="utf-8")
        print(title_or_placeholder(second))
