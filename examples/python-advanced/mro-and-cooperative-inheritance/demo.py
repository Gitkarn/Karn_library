class Scan:
    def stages(self):
        return ["scan"]


class Normalize(Scan):
    def stages(self):
        return ["normalize", *super().stages()]


class Label(Scan):
    def stages(self):
        return ["label", *super().stages()]


class Report(Normalize, Label):
    pass


class BrokenNormalize(Scan):
    def stages(self):
        return ["normalize", *Scan.stages(self)]


class BrokenReport(BrokenNormalize, Label):
    pass


names = [cls.__name__ for cls in Report.__mro__]
assert names == ["Report", "Normalize", "Label", "Scan", "object"]
assert BrokenReport().stages() == ["normalize", "scan"]
assert Report().stages() == ["normalize", "label", "scan"]
print("MRO:", " → ".join(names))
print("직접 호출:", ", ".join(BrokenReport().stages()))
print("협력 호출:", ", ".join(Report().stages()))
