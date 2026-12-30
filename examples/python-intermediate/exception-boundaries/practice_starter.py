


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
    # 1. 정수로 변환하고 변환 실패의 원인을 연결하세요. 음수도 거부하세요.
    return 0


def collect_titles(paths):
    # 2. 읽을 수 있는 제목과 건너뛴 파일 이름을 각각 목록에 모으세요.
    return [], []


def show_titles(paths, emit):
    # 3. 제목을 출력하고 건너뛴 파일이 있으면 1을 반환하세요.
    return 0
