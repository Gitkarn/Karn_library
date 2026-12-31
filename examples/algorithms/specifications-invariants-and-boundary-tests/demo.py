def count_positive(values):
    """정수 리스트에서 0보다 큰 원소의 개수를 반환한다."""
    count = 0
    for value in values:
        if value > 0:
            count += 1
    return count


if __name__ == "__main__":
    for values in ([3, 0, -2, 5], [], [0], [2, 2]):
        print(values, "->", count_positive(values))
