class ScanConfig:
    def __init__(self, max_width):
        self._max_width = max_width

    @property
    def max_width(self):
        return self._max_width

    def label(self):
        return "기본 검사"


config = ScanConfig(80)
vars(config)["max_width"] = 10
assert config.max_width == 80
print("읽기 전용 property:", config.max_width)

try:
    config.max_width = 20
except AttributeError:
    assert config.max_width == 80
    print("대입 거절 후 기존 값:", config.max_width)
else:
    raise AssertionError("읽기 전용 속성 대입이 성공했습니다")

bound = config.label
assert bound.__self__ is config
config.label = "빠른 검사"
print("인스턴스 값:", config.label)
del config.label
print("복원된 메서드:", config.label())
assert config.label() == bound()
