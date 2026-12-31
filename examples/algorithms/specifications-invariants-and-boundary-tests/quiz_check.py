from itertools import product, takewhile
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
count_positive = run_path(str(folder / "demo.py"))["count_positive"]
practice = run_path(str(folder / "practice_solution.py"))

assert count_positive([3, 0, -2, 5]) == 2
assert count_positive([]) == 0 and count_positive([0]) == 0
assert count_positive([2, 2]) == 2
assert practice["first_nonpositive"]([0, 3]) == 0
assert practice["positive_prefix_length"]([0, 3]) == 0
for stop in (-1, 1):
    try:
        practice["count_positive_prefix"]([], stop)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid stop was accepted")

for size in range(6):
    for sample in product((-1, 0, 1), repeat=size):
        values = list(sample)
        assert count_positive(values) == len([value for value in sample if value > 0])
        for stop in range(size + 1):
            prefix = sample[:stop]
            assert practice["count_positive_prefix"](values, stop) == (
                stop - prefix.count(-1) - prefix.count(0)
            )
        prefix_length = len(list(takewhile(lambda value: value > 0, sample)))
        assert practice["first_nonpositive"](values) == (
            prefix_length if prefix_length < size else None
        )
        assert practice["positive_prefix_length"](values) == prefix_length
        assert values == list(sample)

print("경계 검사 통과")
