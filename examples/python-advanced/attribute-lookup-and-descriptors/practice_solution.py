class Width:
    def __set_name__(self, owner, name):
        self.storage = f"_{name}"

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return getattr(instance, self.storage)

    def __set__(self, instance, value):
        if type(value) is not int or value < 1:
            raise ValueError("양의 정수만 허용합니다")
        setattr(instance, self.storage, value)


class Rule:
    max_width = Width()


def describe(rule):
    return f"한도 {rule.max_width}"


first, second = Rule(), Rule()
assert Rule.max_width is vars(Rule)["max_width"]
first.max_width, second.max_width = 80, 40
vars(first)["max_width"] = 10
assert first.max_width == 80 and second.max_width == 40

for bad in (0, -1, True, "60"):
    try:
        first.max_width = bad
    except ValueError:
        assert first.max_width == 80
    else:
        raise AssertionError("잘못된 한도를 받아들였습니다")

print(describe(first), describe(second))
first.max_width = 72
assert first.max_width == 72 and second.max_width == 40
print("복구 뒤", describe(first))
