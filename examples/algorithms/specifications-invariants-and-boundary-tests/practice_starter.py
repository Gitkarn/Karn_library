def count_positive_prefix(values, stop):
    # TODO: 유효한 끝 경계를 검사하고 그 앞의 양수만 센다.
    return 0


def first_nonpositive(values):
    # TODO: 0 이하인 첫 원소의 위치를 찾는다.
    return None


def positive_prefix_length(values):
    # TODO: 첫 경계가 0인 경우와 찾지 못한 경우를 구분한다.
    return 0


if __name__ == "__main__":
    values = [3, 0, -2, 5]
    print(count_positive_prefix(values, 3))
    print(first_nonpositive([0, 3]), first_nonpositive([3]))
    print(positive_prefix_length(values), positive_prefix_length([3, 5]))
