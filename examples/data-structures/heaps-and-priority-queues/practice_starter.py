def is_min_heap(values):
    # TODO: 배열의 모든 부모·자식 쌍을 검사한다.
    return False


def pop_min(values):
    # TODO: 최솟값을 꺼내고, 마지막 원소를 아래로 내려 힙을 복구한다.
    return None


def smallest(values, count):
    # TODO: 원본을 건드리지 않고 작은 값부터 최대 count개를 반환한다.
    return []


if __name__ == "__main__":
    print(is_min_heap([1, 4, 2, 5]))
    heap = [1, 4, 2, 5]
    print(pop_min(heap), heap)
    print(smallest([4, 1, 5, 2], 2))
