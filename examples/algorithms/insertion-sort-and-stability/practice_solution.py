from pathlib import Path
from runpy import run_path


insertion_sort = run_path(str(Path(__file__).with_name("demo.py")))["insertion_sort"]


def is_sorted_by_score(records):
    return all(records[i - 1][0] <= records[i][0] for i in range(1, len(records)))


def top_first(records):
    result = list(records)
    insertion_sort(result, key=lambda record: -record[0])
    return result


def count_inversions(records):
    count = 0
    for left in range(len(records)):
        for right in range(left + 1, len(records)):
            if records[left][0] > records[right][0]:
                count += 1
    return count


if __name__ == "__main__":
    records = [(3, "A"), (1, "B"), (3, "C"), (2, "D")]
    print(is_sorted_by_score(records))
    print(top_first(records))
    print(count_inversions(records))
