from itertools import product

from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

partition = demo["partition"]
quick_sort = demo["quick_sort"]
valid_partition = practice["partition_is_valid"]

assert practice["equal_range"]([]) == (0, 0)
assert practice["equal_range"]([3, 3, 3]) == (0, 3)
assert not valid_partition([1, 2], 0, 0, 0, 2, 1)
assert not valid_partition([3, 2, 1], 0, 1, 2, 3, 2)

for size in range(8):
    for values in product(range(-1, 2), repeat=size):
        items = list(values)
        assert practice["sorted_copy"](items) == sorted(values)
        assert items == list(values)
        assert quick_sort(items) is None and items == sorted(values)
        for lo in range(size):
            for hi in range(lo + 1, size + 1):
                items = list(values)
                less, greater = partition(items, lo, hi)
                assert valid_partition(items, lo, less, greater, hi, values[lo])
                assert sorted(items[lo:hi]) == sorted(values[lo:hi])
                assert items[:lo] == list(values[:lo]) and items[hi:] == list(values[hi:])

# 연속으로 한쪽에 몰리는 분할과 긴 동률 구간 모두 호출 한도 안에서 처리한다.
for values in (list(range(1100)), list(range(1100, 0, -1)), [7] * 1100):
    expected = sorted(values)
    quick_sort(values)
    assert values == expected

print("경계 검사 통과")
