from heapq import heappush, heapreplace
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))

top_k = demo["top_k"]


def smallest_k(values, k):
    return [-value for value in top_k((-value for value in values), k)]


def kth_largest(values, k):
    if k <= 0:
        raise ValueError("k는 1 이상이어야 합니다")
    selected = top_k(values, k)
    if len(selected) < k:
        raise ValueError("입력에 k개 이상의 원소가 필요합니다")
    return selected[-1]


def top_records(records, k):
    if k < 0:
        raise ValueError("k는 음수일 수 없습니다")
    if k == 0:
        return []

    heap = []
    for index, record in enumerate(records):
        rank = (record[0], -index)
        entry = (rank, record)
        if len(heap) < k:
            heappush(heap, entry)
        elif rank > heap[0][0]:
            heapreplace(heap, entry)
    return [record for _, record in sorted(heap, reverse=True)]


if __name__ == "__main__":
    print(smallest_k([4, 1, 4, 7, 6], 3))
    print(kth_largest([4, 1, 4, 7, 6], 3))
    print(top_records([(4, "A"), (4, "B"), (7, "C"), (4, "D")], 2))
