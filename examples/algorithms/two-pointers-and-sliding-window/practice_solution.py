from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))

pair_sum = demo["pair_sum"]


def has_pair(values, target):
    return pair_sum(values, target) is not None


def max_fixed_sum(values, width):
    if not 1 <= width <= len(values):
        raise ValueError("폭은 1 이상이고 입력 길이 이하여야 합니다")
    total = 0
    for index in range(width):
        total += values[index]
    best = total
    for right in range(width, len(values)):
        total += values[right] - values[right - width]
        best = max(best, total)
    return best


def longest_signed_at_most(values, limit):
    best = 0
    for left in range(len(values)):
        total = 0
        for right in range(left, len(values)):
            total += values[right]
            if total <= limit:
                best = max(best, right - left + 1)
    return best


if __name__ == "__main__":
    print(has_pair([1, 2, 4, 6, 8], 10))
    print(max_fixed_sum([-4, 2, -1, 3], 2))
    print(longest_signed_at_most([4, -3], 2))
