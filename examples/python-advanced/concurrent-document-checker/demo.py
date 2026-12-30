"""중급 문서 검사 CLI에 제한된 스레드 실행을 추가한다."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from functools import partial
from itertools import islice
from pathlib import Path
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
base = run_path(str(CLI))
inspect_document = base["inspect_document"]


def ordered_reports(paths, inspect, *, jobs):
    """한 번에 최대 jobs개를 제출하고 입력 순서로 보고서를 내보낸다."""
    if jobs < 1:
        raise ValueError("jobs는 양수여야 합니다")
    names = iter(paths)
    executor = ThreadPoolExecutor(max_workers=jobs)
    pending = deque()
    try:
        for name in islice(names, jobs):
            pending.append(executor.submit(inspect, name))
        while pending:
            yield pending.popleft().result()
            name = next(names, None)
            if name is not None:
                pending.append(executor.submit(inspect, name))
    finally:
        executor.shutdown(wait=True, cancel_futures=True)


def main(argv=None):
    parser = base["build_parser"]()
    parser.add_argument("--jobs", type=int, default=1, help="동시 검사 한도 (기본값: 1)")
    args = base["parse_options"](parser, argv)
    if args.jobs < 1:
        parser.error("--jobs에는 양의 정수가 필요합니다")

    inspect = partial(inspect_document, max_width=args.max_width)
    if args.jobs == 1 or "-" in args.paths:
        reports = (inspect(name) for name in args.paths)
    else:
        reports = ordered_reports(args.paths, inspect, jobs=args.jobs)
    try:
        with closing(reports):
            return base["print_report"](reports, total=len(args.paths))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
