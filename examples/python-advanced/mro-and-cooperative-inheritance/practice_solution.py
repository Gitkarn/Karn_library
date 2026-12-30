class Options:
    def __init__(self, **remaining):
        if remaining:
            raise TypeError(f"알 수 없는 옵션: {', '.join(sorted(remaining))}")
        super().__init__()


class Width(Options):
    def __init__(self, *, max_width, **remaining):
        self.max_width = max_width
        super().__init__(**remaining)


class Source(Options):
    def __init__(self, *, source, **remaining):
        self.source = source
        super().__init__(**remaining)


class ScanOptions(Width, Source):
    pass


class ReversedOptions(Source, Width):
    pass


try:
    ScanOptions(max_width=80, source="stdin", sourc="stdin")
except TypeError as error:
    assert str(error) == "알 수 없는 옵션: sourc"
    print(error)
else:
    raise AssertionError("오타 옵션이 무시됐습니다")

for config in (ScanOptions, ReversedOptions):
    result = config(max_width=80, source="stdin")
    assert (result.max_width, result.source) == (80, "stdin")
    print(config.__name__, result.max_width, result.source)
