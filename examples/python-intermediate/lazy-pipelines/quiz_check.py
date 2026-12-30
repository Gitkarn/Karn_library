from itertools import islice
from pathlib import Path
from runpy import run_path

# 격리 모드에서도 같은 폴더의 예제를 파일 경로로 불러온다.
here = Path(__file__).resolve().parent
demo = run_path(str(here / "demo.py"))
blank_findings = demo["blank_findings"]
practice_solution = run_path(str(here / "practice_solution.py"))
consecutive_blanks = practice_solution["consecutive_blanks"]
first_labels = practice_solution["first_labels"]
preview = practice_solution["preview"]


def tracked(name, lines, visits):
    for number, line in enumerate(lines, start=1):
        visits.append((name, number))
        yield line


def main():
    visits = []
    documents = [
        ("first", tracked("first", ["title", "", "tail"], visits)),
        ("second", tracked("second", [" "], visits)),
    ]
    findings = blank_findings(documents)
    assert visits == []

    assert list(islice(findings, 1)) == [("first", 2)]
    assert visits == [("first", 1), ("first", 2)]
    assert list(findings) == [("second", 1)]
    assert visits == [("first", 1), ("first", 2), ("first", 3), ("second", 1)]
    assert list(findings) == []
    assert list(consecutive_blanks(iter([1, 3, 4, 5]))) == [(3, 4), (4, 5)]
    assert list(consecutive_blanks([3])) == []
    assert first_labels(3) == [1, 2, 3]
    assert first_labels(0) == []
    assert preview([("empty", [])], 2) == []

    # 독립 실행에서 잘못된 한도를 거절하고, 유효한 한도로 다시 요청한다.
    visits.clear()
    documents = [("retry", tracked("retry", [""], visits))]
    try:
        preview(documents, -1)
    except ValueError:
        assert visits == []
    else:
        raise AssertionError("expected ValueError")
    assert preview(documents, 1) == [("retry", 1)]
    print("lazy pipeline checks passed")


if __name__ == "__main__":
    main()
