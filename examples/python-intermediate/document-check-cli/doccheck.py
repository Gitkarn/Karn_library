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


def parse_options(parser: argparse.ArgumentParser, argv: Sequence[str] | None) -> argparse.Namespace:
    args = parser.parse_args(argv)
    if args.max_width < 1:
        parser.error("--max-width에는 양의 정수가 필요합니다")
    args.paths = args.paths or ["-"]
    if args.paths.count("-") > 1:
        parser.error("표준 입력(-)은 한 번만 지정하세요")
    return args


@dataclass(frozen=True)
class DocumentReport:
    label: str
    findings: tuple[Finding, ...] = ()
    error: str | None = None


def inspect_document(name: str, *, max_width: int) -> DocumentReport:
    label = "<stdin>" if name == "-" else repr(name)
    try:
        content = read_document(name)
    except UnicodeDecodeError:
        return DocumentReport(label, error="UTF-8 디코딩 실패")
    except OSError:
        return DocumentReport(label, error="파일 읽기 실패")
    return DocumentReport(label, tuple(check_lines(content.splitlines(), max_width=max_width)))


def print_report(reports: Iterable[DocumentReport], *, total: int) -> int:
    findings = 0
    errors = 0
    for report in reports:
        if report.error is not None:
            print(f"{report.label}: {report.error}", file=sys.stderr)
            errors += 1
            continue
        for finding in report.findings:
            print(f"{report.label}:{finding.line}: {finding.message}")
            findings += 1

    print(f"문서 {total}개, 위반 {findings}건, 읽기 오류 {errors}건")
    if errors:
        return 2
    return int(findings > 0)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_options(build_parser(), argv)
    reports = (inspect_document(name, max_width=args.max_width) for name in args.paths)
    return print_report(reports, total=len(args.paths))


if __name__ == "__main__":
    raise SystemExit(main())
