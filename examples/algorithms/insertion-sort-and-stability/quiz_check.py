from itertools import product
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
insertion_sort = run_path(str(folder / "demo.py"))["insertion_sort"]
practice = run_path(str(folder / "practice_solution.py"))


def score(record):
    return record[0]


records = [(3, "A"), (1, "B"), (3, "C"), (2, "D")]
assert practice["count_inversions"](records) == 3
assert practice["top_first"](records) == [(3, "A"), (3, "C"), (2, "D"), (1, "B")]
assert practice["count_inversions"]([(2, a) for a in "ABC"]) == 0
assert practice["count_inversions"]([(k, k) for k in (3, 2, 1)]) == 3

for size in range(7):
    for scores in product((-1, 0, 1), repeat=size):
        original = list(zip(scores, range(size)))
        records = original.copy()
        expected = sorted(original, key=score)
        assert practice["is_sorted_by_score"](records) == (records == expected)
        assert practice["top_first"](records) == sorted(original, key=score, reverse=True)
        assert records == original
        comparisons = []

        class Key:
            def __init__(self, value):
                self.value = value

            def __lt__(self, other):
                result = self.value < other.value
                comparisons.append(result)
                return result

        assert insertion_sort(records, key=lambda record: Key(score(record))) is None
        assert records == expected
        # 성공한 비교마다 오른쪽으로 한 칸 이동한다.
        assert sum(comparisons) == practice["count_inversions"](original)
        if original == expected:
            assert len(comparisons) == max(0, size - 1)

print("경계 검사 통과")
