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
    return list(islice(blank_findings(documents), limit))


def consecutive_blanks(numbers):
    for left, right in pairwise(numbers):
        if right == left + 1:
            yield left, right


def first_labels(size):
    return list(islice(count(1), size))


if __name__ == "__main__":
    documents = [("intro", iter(["title", "", " "]))]
    print(preview(documents, 1))
    print(list(consecutive_blanks(iter([2, 3, 5, 6]))))
    print(first_labels(3))
