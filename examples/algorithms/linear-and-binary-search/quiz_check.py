from bisect import bisect_left, bisect_right
from itertools import combinations_with_replacement
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

assert demo["linear_first"]([3, 1, 3], 3) == 0
assert demo["binary_first"]([1, 3, 3, 3, 7], 3) == 1
assert demo["binary_first"]([1, 3, 3, 3, 7], 4) is None
assert demo["lower_bound"]([], 3) == 0
assert demo["binary_first"]([], 3) is None
try:
    practice["range_count"]([], 2, 1)
except ValueError:
    pass
else:
    raise AssertionError("reversed value range was accepted")

for size in range(6):
    for values in combinations_with_replacement((-1, 0, 1), size):
        for target in range(-2, 3):
            left, right = bisect_left(values, target), bisect_right(values, target)
            expected = next((i for i, value in enumerate(values) if value == target), None)
            assert demo["linear_first"](values, target) == expected
            assert demo["binary_first"](values, target) == expected
            assert demo["lower_bound"](values, target) == left
            assert practice["upper_bound"](values, target) == right
            assert practice["equal_range"](values, target) == (left, right)
        for low, high in combinations_with_replacement(range(-2, 3), 2):
            assert practice["range_count"](values, low, high) == sum(
                low <= value < high for value in values
            )

print("경계 검사 통과")
