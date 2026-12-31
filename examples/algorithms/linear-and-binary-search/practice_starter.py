from pathlib import Path
from runpy import run_path


lower_bound = run_path(str(Path(__file__).with_name("demo.py")))["lower_bound"]


def upper_bound(values, target):
    # TODO: target보다 큰 첫 값의 위치를 구한다.
    return len(values)


def equal_range(values, target):
    # TODO: target이 차지하는 반열린 구간의 두 경계를 구한다.
    return 0, 0


def range_count(values, low, high):
    # TODO: 값이 low 이상이고 high 미만인 원소를 센다.
    return 0


if __name__ == "__main__":
    values = [1, 3, 3, 3, 7]
    print(upper_bound(values, 3))
    print(equal_range(values, 3), equal_range(values, 4))
    print(range_count(values, 3, 7))
