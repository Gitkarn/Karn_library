from pathlib import Path
from runpy import run_path


lower_bound = run_path(str(Path(__file__).with_name("demo.py")))["lower_bound"]


def upper_bound(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if values[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def equal_range(values, target):
    return lower_bound(values, target), upper_bound(values, target)


def range_count(values, low, high):
    if low > high:
        raise ValueError("low must be <= high")
    return lower_bound(values, high) - lower_bound(values, low)


if __name__ == "__main__":
    values = [1, 3, 3, 3, 7]
    print(upper_bound(values, 3))
    print(equal_range(values, 3), equal_range(values, 4))
    print(range_count(values, 3, 7))
