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


def select(lines: Iterable[str], predicate: Callable[[str], bool]) -> list[int]:
    return matching_lines(lines, predicate)


class MaxWidth:
    def __init__(self, limit: int) -> None:
        self.limit = limit

    def __call__(self, line: str, /, *, number: int) -> str | None:
        return f"{number}: too long" if len(line) > self.limit else None


def apply_rule(lines: Iterable[str], rule: Rule) -> list[str]:
    return findings(lines, rule)


if __name__ == "__main__":
    print(select(["", "Title"], bool))
    print(apply_rule(["ok", "long"], MaxWidth(3)))
