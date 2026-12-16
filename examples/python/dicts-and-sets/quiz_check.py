# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
nums = [3, 1, 2]
assert sorted(nums) == [1, 2, 3] and nums == [3, 1, 2]  # Q1: 5강 복습, sorted는 새 리스트
d = {"a": 1}
try:
    d["b"]
    raise SystemExit("없는 키 조회는 KeyError여야 한다")
except KeyError:
    pass
assert d.get("b") is None and d.get("b", 0) == 0        # Q2: get은 오류 대신 None이나 기본값
for bad in ([1, 2], {1}, {1: 2}, (1, [2])):
    try:
        {bad: 1}
        raise SystemExit("키가 될 수 없어야 한다")
    except TypeError:
        pass                                            # Q3: 리스트 등은 키가 될 수 없다
for ok in (1, "s", 2.5, True, None, (1, 2)):
    assert {ok: 1}[ok] == 1                             # 이론 1: 키가 되는 값의 예
a, b = {1, 2, 3}, {3, 4}
assert a & b == {3} and a | b == {1, 2, 3, 4} and a - b == {1, 2}  # Q4: 교, 합, 차
assert type({}) is dict and type(set()) is set and type({1}) is set  # Q5: {}는 딕셔너리
d = {"b": 1, "a": 2}
assert list(d) == ["b", "a"] and list(d.keys()) == ["b", "a"] and list(d.values()) == [1, 2]  # 이론 2: 순회는 키, 삽입 순서
d2 = {"x": 1, "y": 2}
del d2["x"]
d2["x"] = 3
assert list(d2) == ["y", "x"]                           # 이론 1: 지웠다 다시 넣으면 끝으로
d2["y"] = 9
assert list(d2) == ["y", "x"]                           # 이론 1: 값만 바꾸면 순서 유지
counts = {}
for w in ["a", "b", "a"]:
    counts[w] = counts.get(w, 0) + 1
assert counts == {"a": 2, "b": 1}                       # 이론 4: 빈도 세기
assert sorted({3, 1, 2, 3, 1}) == [1, 2, 3] and len({1, 1, 2}) == 2  # 이론 3: 중복 제거
assert list(dict.fromkeys(["b", "a", "b", "c", "a"])) == ["b", "a", "c"]  # 이론 4: 처음 나온 순서 유지
s = {1}
s.add(1)
s.add(2)
s.discard(9)
assert s == {1, 2}
try:
    s.remove(9)
    raise SystemExit("없는 원소의 remove는 KeyError여야 한다")
except KeyError:
    pass
try:
    counts["z"] += 1
    raise SystemExit("처음 보는 키에 +=는 KeyError여야 한다")
except KeyError:
    pass                                        # 이론 4 흔한 오해
try:
    {[1]}
    raise SystemExit("리스트는 집합 원소가 될 수 없다")
except TypeError:
    pass                                        # 이론 3: 원소도 해시 가능해야 한다
assert hash(1) == hash(1.0) == hash(True) and 1 == 1.0 == True   # 이론 1: 같다고 비교되면 해시값도 같다
assert hash((1, 2)) == hash((1, 2))
for unhashable in ([], {}, set(), (1, [2])):
    try:
        hash(unhashable)
        raise SystemExit("해시를 계산할 수 없어야 한다")
    except TypeError:
        pass
try:
    sorted({1, "a"})
    raise SystemExit("비교할 수 없는 원소는 정렬할 수 없다")
except TypeError:
    pass                                                    # 이론 2·3: sorted는 원소끼리 비교할 수 있을 때만
print("quiz ok")
