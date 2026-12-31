from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))

partition = demo["partition"]
quick_sort = demo["quick_sort"]


def equal_range(values):
    if not values:
        return 0, 0
    return partition(values, 0, len(values))


def sorted_copy(values):
    result = list(values)
    quick_sort(result)
    return result


def partition_is_valid(values, lo, less, greater, hi, pivot):
    return (
        0 <= lo <= less < greater <= hi <= len(values)
        and all(value < pivot for value in values[lo:less])
        and all(value == pivot for value in values[less:greater])
        and all(value > pivot for value in values[greater:hi])
    )


if __name__ == "__main__":
    values = [3, 1, 3, 5]
    less, greater = equal_range(values)
    print((less, greater))
    print(sorted_copy(values))
    print(partition_is_valid(values, 0, less, greater, len(values), 3))
