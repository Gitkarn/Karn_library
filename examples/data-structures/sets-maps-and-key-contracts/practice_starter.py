def unique_labels(labels):
    # TODO: 정규화한 키로 중복을 없애고 첫 표기를 입력 순서대로 남긴다.
    return []


def lookup(items, label):
    # TODO: (키가 있는가, 값)을 반환한다. 없으면 두 번째 값은 None이다.
    return False, None


def sorted_rows(items):
    # TODO: (값, 키) 기준으로 (키, 값) 쌍의 리스트를 정렬한다.
    return []


if __name__ == "__main__":
    print(unique_labels([" PlUm ", "pear", "PLUM"]))
    print(lookup({"plum": None}, " PLUM "), lookup({"plum": None}, "pear"))
    print(sorted_rows({"pear": 2, "plum": 1, "apple": 2}))
