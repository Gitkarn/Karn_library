# Q1: iter(list)는 각각 독립적인 진행 위치를 만든다.
items = ["title", "body"]
a, b = iter(items), iter(items)
assert next(a) == "title" and next(b) == "title"

# Q2: iter(iterator)는 같은 객체를 돌려준다.
assert iter(a) is a
assert next(iter(a)) == "body"

# Q3: for는 남은 위치부터 소비하며 소진 후 next의 기본값을 받을 수 있다.
seen = []
for item in a:
    seen.append(item)
assert seen == []
end = object()
assert next(a, end) is end


# Q4: 제너레이터 함수의 본문은 다음 값을 요청할 때 진행된다.
def findings(lines):
    for line in lines:
        visits.append(line)
        if not line.strip():
            yield "blank"


visits = []
lines = ["title", "", "body"]
stream = findings(lines)
assert visits == []
assert next(stream) == "blank" and visits == ["title", ""]
assert list(stream) == [] and visits == lines

# Q5: 재생성은 재순회 가능한 원본을 필요로 한다.
assert list(findings(lines)) == list(findings(lines)) == ["blank"]
one_shot = iter(lines)
assert list(findings(one_shot)) == ["blank"]
assert list(findings(one_shot)) == []

print("퀴즈 확인 완료")
