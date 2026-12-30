"""인자 해석과 폭 판정을 분리한 작은 명령줄 도구."""

import argparse
from collections.abc import Sequence


def is_too_wide(line: str, width: int) -> bool:
    return len(line) > width


def positive_int(value: str) -> int:
    try:
        width = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("양의 정수가 필요합니다") from None
    if width < 1:
        raise argparse.ArgumentTypeError("양의 정수가 필요합니다")
    return width


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="문자열의 길이를 검사합니다.", allow_abbrev=False)
    parser.add_argument("line", nargs="?", default="Hello")
    parser.add_argument("--max-width", type=positive_int, default=5)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print("한도 초과" if is_too_wide(args.line, args.max_width) else "통과")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
