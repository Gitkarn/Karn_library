import argparse


def count_words(line: str) -> int:
    return len(line.split())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("line", nargs="?", default="두 단어")
    parser.add_argument("--label", action="store_true")
    args = parser.parse_args(argv)
    prefix = "단어 수: " if args.label else ""
    print(f"{prefix}{count_words(args.line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
