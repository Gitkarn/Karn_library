def bucket_counts(keys, capacity):
    # TODO: 삽입할 서로 다른 정수 키의 버킷별 개수를 반환한다.
    return [0] * capacity


def growth_moves(count):
    # TODO: 빈 표에 서로 다른 키 count개를 넣으며 재배치한 항목 수를 합한다.
    return 0


def probe_find(slots, key, deleted):
    # TODO: 선형 탐사로 키를 찾아 슬롯 번호를 반환하고, 없으면 None을 반환한다.
    return None


if __name__ == "__main__":
    print(bucket_counts([1, 5, 2, 5], 4))
    print(growth_moves(7))
    marker = object()
    print(probe_find([7, None, None, marker], 7, marker))
