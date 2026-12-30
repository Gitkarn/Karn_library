from itertools import chain, islice


def numbered_lines(name, lines):
    for number, line in enumerate(lines, start=1):
        yield name, number, line


def blank_findings(documents):
    sources = (numbered_lines(name, lines) for name, lines in documents)
    for name, number, line in chain.from_iterable(sources):
        if not line.strip():
            yield name, number


def traced_lines(lines):
    for line in lines:
        print(f"read {line!r}")
        yield line


def main():
    documents = [
        ("intro", traced_lines(["heading", "", "body"])),
        ("notes", traced_lines([" ", "end"])),
    ]
    findings = blank_findings(documents)
    print("ready")
    print("preview:", list(islice(findings, 1)))
    print("rest:", list(findings))


if __name__ == "__main__":
    main()
