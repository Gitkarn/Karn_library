class Options:
    def __init__(self, **remaining):
        # 1. 처리하지 않은 옵션을 거절하고 체인을 끝내세요.
        pass


class Width(Options):
    def __init__(self, *, max_width, **remaining):
        # 2. 자기 옵션을 저장하고 남은 옵션을 넘기세요.
        pass


class Source(Options):
    def __init__(self, *, source, **remaining):
        # 2. 자기 옵션을 저장하고 남은 옵션을 넘기세요.
        pass


class ScanOptions(Width, Source):
    # 3. 오타가 있는 옵션과 올바른 옵션으로 생성해 보세요.
    pass
