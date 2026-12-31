from pathlib import Path
from runpy import run_path


insertion_sort = run_path(str(Path(__file__).with_name("demo.py")))["insertion_sort"]


def is_sorted_by_score(records):
    # TODO: 인접한 키 쌍의 순서를 검사한다.
    return False


def top_first(records):
    # TODO: 복사본을 만들고 큰 점수가 먼저 오도록 키를 준다.
    return list(records)


def count_inversions(records):
    # TODO: 원래 순서에서 앞쪽 점수가 더 큰 쌍을 센다.
    return 0


if __name__ == "__main__":
    records = [(3, "A"), (1, "B"), (3, "C"), (2, "D")]
    print(is_sorted_by_score(records))
    print(top_first(records))
    print(count_inversions(records))
