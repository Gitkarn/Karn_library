def pair_sum(values, target):
    """정렬된 정수 리스트에서 합이 target인 두 인덱스 또는 None을 반환한다."""
    left, right = 0, len(values) - 1
    while left < right:
        total = values[left] + values[right]
        if total == target:
            return left, right
        if total < target:
            left += 1
        else:
            right -= 1
    return None


def longest_at_most(values, limit):
    """비음수 정수 리스트에서 합이 limit 이하인 최장 구간의 길이를 반환한다."""
    if limit < 0:
        raise ValueError("limit은 음수일 수 없습니다")

    left = total = best = 0
    for right, value in enumerate(values, start=1):
        if value < 0:
            raise ValueError("원소는 음수일 수 없습니다")
        total += value
        while total > limit:
            total -= values[left]
            left += 1
        best = max(best, right - left)
    return best


if __name__ == "__main__":
    print("두 인덱스", pair_sum([1, 2, 4, 6, 8], 10))
    print("최장 길이", longest_at_most([2, 1, 3, 1, 1], 4))
