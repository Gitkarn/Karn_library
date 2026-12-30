from itertools import chain, count, islice, pairwise


def numbered_lines(name, lines):
    for number, line in enumerate(lines, start=1):
        yield name, number, line


def blank_findings(documents):
    sources = (numbered_lines(name, lines) for name, lines in documents)
    for name, number, line in chain.from_iterable(sources):
        if not line.strip():
            yield name, number


def preview(documents, limit):
    # 1. 파이프라인에서 지적 사항을 최대 limit개만 꺼내세요.
    return []


def consecutive_blanks(numbers):
    # 2. 앞뒤 번호의 차이가 1인 쌍만 내보내세요.
    yield from ()


def first_labels(size):
    # 3. 1부터 시작하는 무한 이터레이터에서 size개만 꺼내세요.
    return []
