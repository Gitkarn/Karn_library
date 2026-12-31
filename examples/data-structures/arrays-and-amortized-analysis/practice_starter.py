def read_slot(slots, size, index):
    # TODO: 논리 범위를 검사한 뒤 슬롯의 값을 반환한다.
    return None


def insert_slot(slots, size, index, value):
    # TODO: 여유 공간을 확인하고 오른쪽부터 옮긴다.
    return size


def copied_after(appends):
    # TODO: 용량 1에서 시작해 확장 때 복사하는 슬롯 수를 센다.
    return None


if __name__ == "__main__":
    buffer = [7, 9, None, None]
    print(read_slot(buffer, 2, 1))
    size = insert_slot(buffer, 2, 1, 8)
    print(buffer[:size])
    print(copied_after(5))
