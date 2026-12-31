def linear_first(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index
    return None


def lower_bound(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def binary_first(values, target):
    index = lower_bound(values, target)
    if index < len(values) and values[index] == target:
        return index
    return None


if __name__ == "__main__":
    values = [1, 3, 3, 3, 7]
    print(linear_first([7, 3, 1, 3], 3), binary_first(values, 3))
    for target in (0, 3, 4, 8):
        print(target, lower_bound(values, target), binary_first(values, target))
