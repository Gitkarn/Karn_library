from itertools import product
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
recursive_sum = run_path(str(folder / "demo.py"))["recursive_sum"]
practice = run_path(str(folder / "practice_solution.py"))

assert recursive_sum([4, -1, 2]) == 5
assert recursive_sum([]) == 0 and recursive_sum([-4]) == -4
assert practice["count_zeroes"]([4, 0, -1, 0, 2]) == 2
for stop in (-1, 4):
    try:
        practice["sum_prefix"]([4, -1, 2], stop)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid stop was accepted")

for size in range(7):
    for sample in product((-2, 0, 3), repeat=size):
        values = list(sample)
        assert recursive_sum(values) == practice["iterative_sum"](values) == sum(sample)
        assert practice["count_zeroes"](values) == sample.count(0)
        for stop in range(size + 1):
            assert practice["sum_prefix"](values, stop) == sum(sample[:stop])
        assert values == list(sample)

print("경계 검사 통과")
