from collections.abc import Callable, Iterable
from typing import Protocol, runtime_checkable


def matching_lines(lines: Iterable[str], matches: Callable[[str], bool]) -> list[int]:
    return [number for number, line in enumerate(lines, start=1) if matches(line)]


@runtime_checkable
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


class BlankLine:
    def __call__(self, line: str, /, *, number: int) -> str | None:
        return None if line.strip() else f"{number}: blank line"


def wrong_keyword(line: str, /, *, index: int) -> str:
    return f"{index}: {line}"


def main():
    lines = ["Title", ""]
    print("matches:", matching_lines(lines, lambda line: not line.strip()))
    print("findings:", findings(lines, BlankLine()))
    print("runtime check:", isinstance(wrong_keyword, Rule))
    try:
        # 잘못된 구현이 외부에서 넘어온 경우를 재현한다.
        findings(lines, wrong_keyword)
    except TypeError:
        print("call rejected: number keyword")
    print("retry:", findings(lines, BlankLine()))


if __name__ == "__main__":
    main()
