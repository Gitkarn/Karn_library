from contextlib import ExitStack, contextmanager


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
    # 1. with 블록 안에서 제목을 읽고 반환하세요.
    return ""


def read_titles(paths):
    # 2. ExitStack으로 파일을 열고 제목들을 반환하세요.
    return []


def title_or_placeholder(path):
    # 3. 제목이 비어 있을 때만 대체 문자열을 반환하세요.
    return first_title(path)
