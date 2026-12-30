import argparse
import cProfile
from pathlib import Path
import pstats
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


def baseline(documents, max_width):
    return [
        (name, tuple(check_lines(text.splitlines(), max_width=max_width)))
        for name, text in documents
    ]


def reuse_results(documents, max_width):
    findings_by_text = {}
    report = []
    for name, text in documents:
        if text not in findings_by_text:
            findings_by_text[text] = tuple(check_lines(text.splitlines(), max_width=max_width))
        report.append((name, findings_by_text[text]))
    return report


def profile_report(scan, documents, max_width):
    profiler = cProfile.Profile()
    result = profiler.runcall(scan, documents, max_width)
    return result, pstats.Stats(profiler)


def count_inspections(stats, scan):
    code = scan.__code__
    key = (code.co_filename, code.co_firstlineno, code.co_name)
    return stats.stats[key][1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()

    # 불변 스냅샷을 준비한 뒤 계산 구간만 프로파일링한다.
    documents = tuple(
        (f"doc-{i}.md", ("제목 \n\n", "완료\n")[i % 2])
        for i in range(12)
    )
    expected, before = profile_report(baseline, documents, 2)
    result, after = profile_report(reuse_results, documents, 2)
    assert result == expected
    assert len(expected) == 12 and sum(len(items) for _, items in result) == 12

    baseline_calls = count_inspections(before, check_lines)
    reuse_calls = count_inspections(after, check_lines)
    # check_lines는 generator다. 통계에는 yield 뒤 재개와 소진도 잡힐 수 있다.
    assert 0 < reuse_calls < baseline_calls
    print("문서 순서·이름·위반 내용 일치")
    print("중복 본문에서 줄 검사 호출 감소")

    if args.profile:
        for label, stats in (("기준", before), ("본문 재사용", after)):
            print(label)
            stats.strip_dirs().sort_stats(pstats.SortKey.CUMULATIVE).print_stats(8)


if __name__ == "__main__":
    main()
