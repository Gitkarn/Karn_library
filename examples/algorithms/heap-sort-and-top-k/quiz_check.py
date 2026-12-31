from itertools import product

from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

heap_sort = demo["heap_sort"]
top_k = demo["top_k"]
smallest_k = practice["smallest_k"]
kth_largest = practice["kth_largest"]
top_records = practice["top_records"]


def unread():
    raise AssertionError("k가 0이면 입력을 소비하면 안 된다")
    yield


assert top_k(unread(), 0) == []
assert top_records(unread(), 0) == []
assert top_records([(3, "A"), (3, "B"), (3, "C")], 2) == [(3, "A"), (3, "B")]

for function, values, k in (
    (top_k, [], -1),
    (smallest_k, [], -1),
    (kth_largest, [1], 0),
    (kth_largest, [1], 2),
    (top_records, [], -1),
):
    try:
        function(values, k)
    except ValueError:
        pass
    else:
        raise AssertionError("잘못된 k")

for size in range(7):
    for values in product(range(-1, 2), repeat=size):
        items = list(values)
        ordered = sorted(items)
        assert heap_sort(items) == ordered
        assert items == list(values)
        records = list(zip(values, range(size, 0, -1)))
        by_score = sorted(records, key=lambda record: record[0], reverse=True)
        for k in range(size + 2):
            assert top_k(iter(items), k) == ordered[::-1][:k]
            assert smallest_k(iter(items), k) == ordered[:k]
            assert top_records(iter(records), k) == by_score[:k]
            if 1 <= k <= size:
                assert kth_largest(iter(items), k) == ordered[-k]

print("경계 검사 통과")
