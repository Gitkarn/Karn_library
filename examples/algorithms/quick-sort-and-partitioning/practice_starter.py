def equal_range(values):
    """첫 원소를 피벗으로 하는 분할의 동률 범위를 반환한다."""
    raise NotImplementedError


def sorted_copy(values):
    """원본을 보존하며 오름차순 복사본을 반환한다."""
    raise NotImplementedError


def partition_is_valid(values, lo, less, greater, hi, pivot):
    """세 구간과 경계 순서가 분할 계약을 지키는지 검사한다."""
    raise NotImplementedError
