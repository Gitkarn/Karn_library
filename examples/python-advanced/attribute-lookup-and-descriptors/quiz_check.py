class Base:
    @property
    def width(self):
        return 80

    def label(self):
        return "기본 검사"


class Override(Base):
    width = 40

    def __getattr__(self, name):
        if name == "source":
            return "stdin"
        raise AttributeError(name)


# Q1: 읽기 전용 property가 인스턴스 딕셔너리의 같은 키보다 앞선다.
rule = Base()
vars(rule)["width"] = 10
assert rule.width == 80

# Q2: 인스턴스 변수는 비데이터 descriptor를 가리고 지우면 다시 바인딩한다.
rule.label = "미리보기"
assert rule.label == "미리보기"
del rule.label
assert rule.label.__self__ is rule and rule.label() == "기본 검사"

# Q3: 클래스 접근에서는 인스턴스를 바인딩하지 않는다.
assert Base.label is vars(Base)["label"]
assert Base.label(rule) == rule.label()

# Q4: MRO에서 같은 이름의 첫 클래스 값만 후보가 된다.
preview = Override()
preview.width = 20
assert preview.width == 20 and Override.width == 40

# Q5: 없는 이름의 일반 조회에서는 __getattr__가 기회를 얻는다.
assert preview.source == "stdin"
try:
    object.__getattribute__(preview, "source")
except AttributeError:
    assert getattr(preview, "unknown", "없음") == "없음"
else:
    raise AssertionError("직접 호출이 __getattr__를 실행했습니다")

print("퀴즈 확인 완료")
