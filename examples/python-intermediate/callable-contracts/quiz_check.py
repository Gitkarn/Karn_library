from pathlib import Path
from runpy import run_path

# 격리 모드에서도 같은 폴더의 예제를 파일 경로로 불러온다.
here = Path(__file__).resolve().parent
demo = run_path(str(here / "demo.py"))
BlankLine = demo["BlankLine"]
Rule = demo["Rule"]
findings = demo["findings"]
matching_lines = demo["matching_lines"]
wrong_keyword = demo["wrong_keyword"]
practice_solution = run_path(str(here / "practice_solution.py"))
MaxWidth = practice_solution["MaxWidth"]
apply_rule = practice_solution["apply_rule"]
select = practice_solution["select"]


def wrong_result(line: str, /, *, number: int) -> int:
    return number


def marker(line: str, /, *, number: int) -> str | None:
    return "" if line == "flag" else None


def main():
    assert matching_lines(iter(["", "text"]), bool) == [2]
    assert select(iter(["text", " "]), lambda line: not line.strip()) == [2]
    assert findings(["flag", "skip"], marker) == [""]
    assert apply_rule(["abc", "abcd"], MaxWidth(3)) == ["2: too long"]
    assert apply_rule([], MaxWidth(3)) == []
    assert isinstance(BlankLine(), Rule)
    assert isinstance(wrong_keyword, Rule)
    assert isinstance(wrong_result, Rule)
    assert not isinstance(object(), Rule)

    try:
        findings([""], wrong_keyword)
    except TypeError:
        pass
    else:
        raise AssertionError("keyword must be supported")

    try:
        apply_rule([""], wrong_result)
    except TypeError as error:
        assert str(error) == "rule result must be str or None"
    else:
        raise AssertionError("expected invalid return type")

    assert apply_rule([""], BlankLine()) == ["1: blank line"]
    print("callable contract checks passed")


if __name__ == "__main__":
    main()
