from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))

merge = demo["merge"]
merge_sort = demo["merge_sort"]


def merge_descending(left, right):
    return merge(left, right, key=lambda record: -record[0])


def sort_by_score(records):
    return merge_sort(records, key=lambda record: record[0])


def cross_inversions(left, right):
    count = 0
    j = 0
    for value in left:
        while j < len(right) and right[j] < value:
            j += 1
        count += j
    return count


if __name__ == "__main__":
    print(merge_descending([(5, "A"), (2, "B")], [(5, "C"), (1, "D")]))
    print(sort_by_score([(2, "A"), (1, "B"), (2, "C")]))
    print(cross_inversions([2, 4], [1, 2, 3]))
