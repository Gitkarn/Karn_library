def merge(left, right, key):
    """정렬된 두 리스트를 안정적으로 병합한다."""
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1
    return result


def merge_sort(items, key):
    """입력을 보존하고 정렬된 새 리스트를 반환한다."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return merge(left, right, key)


if __name__ == "__main__":
    records = [(3, "A"), (1, "B"), (3, "C"), (2, "D")]
    print(merge_sort(records, key=lambda record: record[0]))
    print("원본", records)
