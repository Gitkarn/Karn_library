from heapq import heapify, heappop, heappush, heapreplace


def heap_sort(values):
    """최소 힙에서 순서대로 꺼내 오름차순 새 리스트를 만든다."""
    heap = list(values)
    heapify(heap)
    return [heappop(heap) for _ in range(len(heap))]


def top_k(values, k):
    """정수 입력에서 가장 큰 min(k, n)개를 내림차순으로 반환한다."""
    if k < 0:
        raise ValueError("k는 음수일 수 없습니다")
    if k == 0:
        return []

    heap = []
    for value in values:
        if len(heap) < k:
            heappush(heap, value)
        elif value > heap[0]:
            heapreplace(heap, value)
    return sorted(heap, reverse=True)


if __name__ == "__main__":
    values = [4, 1, 4, 7, 6]
    print("전체 정렬", heap_sort(values))
    print("상위 3개", top_k(iter(values), 3))
