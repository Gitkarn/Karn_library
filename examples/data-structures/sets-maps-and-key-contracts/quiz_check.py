from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

assert demo["catalog"]([]) == ({}, set())
assert demo["item_key"](" Straße ") == demo["item_key"]("STRASSE")
assert hash(demo["item_key"](" PlUm ")) == hash(demo["item_key"]("plum"))
items, changed = demo["catalog"](
    [("Pear", 1), ("PLUM", None), ("pear", 1), (" plum ", None), (" PEAR ", 2)]
)
assert list(items.items()) == [("pear", 2), ("plum", None)]
assert changed == {"pear"}
del items["pear"]
items["pear"] = 3
assert list(items) == ["plum", "pear"]
assert sorted(items) == ["pear", "plum"]

assert practice["unique_labels"]([]) == []
assert practice["unique_labels"]([" PlUm ", "pear", "PLUM"]) == [" PlUm ", "pear"]
assert practice["lookup"](items, " PLUM ") == (True, None)
assert practice["lookup"](items, "apple") == (False, None)
assert practice["sorted_rows"]({}) == []
assert practice["sorted_rows"]({"pear": 2, "plum": 1, "apple": 2}) == [
    ("plum", 1), ("apple", 2), ("pear", 2)
]
print("경계 검사 통과")
