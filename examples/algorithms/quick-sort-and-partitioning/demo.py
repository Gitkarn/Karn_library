def partition(items, lo, hi):
    """비어 있지 않은 [lo, hi)를 피벗보다 작은/같은/큰 구간으로 나눈다."""
    pivot = items[lo]
    less = scan = lo
    greater = hi

    while scan < greater:
        if items[scan] < pivot:
            items[less], items[scan] = items[scan], items[less]
            less += 1
            scan += 1
        elif items[scan] > pivot:
            greater -= 1
            items[scan], items[greater] = items[greater], items[scan]
        else:
            scan += 1
    return less, greater


def quick_sort(items):
    """정수 리스트를 제자리에서 정렬한다."""
    def sort_range(lo, hi):
        while hi - lo > 1:
            less, greater = partition(items, lo, hi)
            # 작은 쪽만 재귀로 처리하고 큰 쪽은 이 호출에서 이어서 처리한다.
            if less - lo < hi - greater:
                sort_range(lo, less)
                lo = greater
            else:
                sort_range(greater, hi)
                hi = less

    sort_range(0, len(items))


if __name__ == "__main__":
    values = [3, 5, 3, 1, 2]
    divided = values.copy()
    print("동률 구간", partition(divided, 0, len(divided)), divided)
    quick_sort(values)
    print("정렬 결과", values)
