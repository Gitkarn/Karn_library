from heapq import heapify, heappop


def is_min_heap(values):
    return all(not values[child] < values[(child - 1) // 2] for child in range(1, len(values)))


def pop_min(values):
    if not values:
        raise IndexError("empty heap")
    root = values[0]
    last = values.pop()
    if values:
        values[0] = last
        parent = 0
        while 2 * parent + 1 < len(values):
            child = 2 * parent + 1
            right = child + 1
            if right < len(values) and values[right] < values[child]:
                child = right
            if not values[child] < values[parent]:
                break
            values[parent], values[child] = values[child], values[parent]
            parent = child
    return root


def smallest(values, count):
    heap = list(values)
    heapify(heap)
    return [heappop(heap) for _ in range(min(count, len(heap)))]


if __name__ == "__main__":
    print(is_min_heap([1, 4, 2, 5]))
    heap = [1, 4, 2, 5]
    print(pop_min(heap), heap)
    print(smallest([4, 1, 5, 2], 2))
