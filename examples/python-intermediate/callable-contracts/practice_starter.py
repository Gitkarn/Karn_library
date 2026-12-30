from collections.abc import Callable, Iterable

from typing import Protocol


def matching_lines(lines: Iterable[str], matches: Callable[[str], bool]) -> list[int]:
    return [number for number, line in enumerate(lines, start=1) if matches(line)]


class Rule(Protocol):
    def __call__(self, line: str, /, *, number: int) -> str | None:
        ...


def findings(lines: Iterable[str], rule: Rule) -> list[str]:
    messages = []
    for number, line in enumerate(lines, start=1):
        message = rule(line, number=number)
        if message is not None:
            if not isinstance(message, str):
                raise TypeError("rule result must be str or None")
            messages.append(message)
    return messages


def select(lines: Iterable[str], predicate) -> list[int]:
    # 1. 판정기의 호출 형식을 표현하고 일치하는 번호를 반환하세요.
    return []


class MaxWidth:
    def __init__(self, limit: int) -> None:
        self.limit = limit

    def __call__(self, line: str, /, *, number: int) -> str | None:
        # 2. 한도를 초과한 줄의 지적 문자열을 반환하세요.
        return None


def apply_rule(lines: Iterable[str], rule: Rule) -> list[str]:
    # 3. 결과 유형을 검증하는 경계 함수를 사용하세요.
    return []
