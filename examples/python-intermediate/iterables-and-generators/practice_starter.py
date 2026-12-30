class DocumentLines:
    def __init__(self, lines):
        self.lines = tuple(lines)

    def __iter__(self):
        # 1. 호출할 때마다 저장한 줄의 새 이터레이터를 반환하세요.
        return iter(())


def blank_line_numbers(lines):
    # 2. 공백 줄의 1부터 시작하는 번호를 yield 하세요.
    yield from ()


def summarize(lines):
    # 3. 결과를 한 번 저장해 개수와 줄 번호 목록을 반환하세요.
    return 0, []
