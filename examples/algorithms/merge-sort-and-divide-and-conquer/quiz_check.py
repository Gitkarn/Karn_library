from itertools import product

from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

merge = demo["merge"]
merge_sort = demo["merge_sort"]
score = lambda record: record[0]
descending = practice["merge_descending"]
cross_inversions = practice["cross_inversions"]

assert merge([(2, "A")], [(2, "B")], score) == [(2, "A"), (2, "B")]
assert merge([], [(1, "B")], score) == [(1, "B")]
assert merge([(1, "A")], [], score) == [(1, "A")]

for size in range(7):
    for keys in product(range(-1, 2), repeat=size):
        records = list(zip(keys, range(size)))
        original = records.copy()
        expected = sorted(records, key=score)
        result = merge_sort(records, score)
        assert result == expected and result is not records
        assert practice["sort_by_score"](records) == expected
        assert records == original
        for mid in range(size + 1):
            left, right = keys[:mid], keys[mid:]
            assert cross_inversions(sorted(left), sorted(right)) == sum(
                first > second for first in left for second in right
            )
            left_desc = sorted(records[:mid], key=score, reverse=True)
            right_desc = sorted(records[mid:], key=score, reverse=True)
            assert descending(left_desc, right_desc) == sorted(records, key=score, reverse=True)

print("경계 검사 통과")
