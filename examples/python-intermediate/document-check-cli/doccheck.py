"""UTF-8 문서의 줄 길이와 줄 끝 공백을 검사한다."""

import argparse
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
import sys


@dataclass(frozen=True)
class Finding:
    line: int
    message: str


def check_lines(lines: Iterable[str], *, max_width: int) -> Iterator[Finding]:
    for number, line in enumerate(lines, start=1):
        if line.endswith((" ", "\t")):
            yield Finding(number, "줄 끝 공백")
        width = len(line)
        if width > max_width:
            yield Finding(number, f"줄 길이 초과 ({width} > {max_width})")


def read_document(name: str) -> str:
    if name == "-":
        return sys.stdin.buffer.read().decode("utf-8")
    return Path(name).read_text(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="doccheck",
        description="UTF-8 문서의 줄 길이와 줄 끝 공백을 검사합니다.",
        allow_abbrev=False,
    )
    parser.add_argument("paths", nargs="*", help="문서 경로. 생략 또는 -는 표준 입력")
    parser.add_argument("--max-width", type=int, default=80, help="줄 길이 한도 (기본값: 80)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.max_width < 1:
        parser.error("--max-width에는 양의 정수가 필요합니다")
    paths = args.paths or ["-"]
    if paths.count("-") > 1:
        parser.error("표준 입력(-)은 한 번만 지정하세요")

    findings = 0
    errors = 0
    for name in paths:
        label = "<stdin>" if name == "-" else repr(name)
        try:
            content = read_document(name)
        except UnicodeDecodeError:
            print(f"{label}: UTF-8 디코딩 실패", file=sys.stderr)
            errors += 1
            continue
        except OSError:
            print(f"{label}: 파일 읽기 실패", file=sys.stderr)
            errors += 1
            continue

        for finding in check_lines(content.splitlines(), max_width=args.max_width):
            print(f"{label}:{finding.line}: {finding.message}")
            findings += 1

    print(f"문서 {len(paths)}개, 위반 {findings}건, 읽기 오류 {errors}건")
    if errors:
        return 2
    return int(findings > 0)


if __name__ == "__main__":
    raise SystemExit(main())
