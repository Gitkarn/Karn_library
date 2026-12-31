from itertools import combinations, product

from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

pair_sum = demo["pair_sum"]
longest = demo["longest_at_most"]
fixed = practice["max_fixed_sum"]
signed = practice["longest_signed_at_most"]

assert pair_sum([2, 2], 4) == (0, 1)
assert pair_sum([2], 4) is None
assert pair_sum([1, 8, 2], 9) is None  # 정렬 전제를 어긴 입력에는 해 (0, 1)가 있어도 놓친다.
assert longest([0, 0], 0) == 2
assert signed([4, -3], 2) == 2
assert fixed([-4, -2, -3], 2) == -5
for function, args in (
    (longest, ([4, -3], 2)),
    (longest, ([], -1)),
    (fixed, ([], 1)),
    (fixed, ([1], 0)),
    (fixed, ([1], 2)),
):
    try:
        function(*args)
    except ValueError:
        pass
    else:
        raise AssertionError("잘못된 입력")


def brute_length(values, limit):
    return max(
        (right - left for left, right in combinations(range(len(values) + 1), 2)
         if sum(values[left:right]) <= limit),
        default=0,
    )


for size in range(6):
    for values in product(range(-1, 3), repeat=size):
        ordered = sorted(values)
        for target in range(-3, 6):
            result = pair_sum(ordered, target)
            exists = any(a + b == target for a, b in combinations(ordered, 2))
            assert (result is not None) == exists
            assert practice["has_pair"](ordered, target) == exists
            if result is not None:
                left, right = result
                assert 0 <= left < right < size and ordered[left] + ordered[right] == target
        for width in range(1, size + 1):
            assert fixed(values, width) == max(
                sum(values[i:i + width]) for i in range(size - width + 1)
            )
        for limit in range(-1, 4):
            expected = brute_length(values, limit)
            assert signed(values, limit) == expected
            if limit >= 0 and all(value >= 0 for value in values):
                assert longest(values, limit) == expected

print("경계 검사 통과")
