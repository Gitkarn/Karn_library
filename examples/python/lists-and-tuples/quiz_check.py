# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
assert list(range(2, 9, 3)) == [2, 5, 8]      # Q1: 4강 복습, 끝 값 9는 포함되지 않는다
a = [3, 1, 2]
b = a.sort()
assert b is None and a == [1, 2, 3]           # Q2: sort()는 None을 돌려주고 a를 정렬한다
a = [1, 2]
b = a
c = a.copy()
a.append(3)
assert b == [1, 2, 3] and c == [1, 2]         # Q3: 별칭은 따라 바뀌고 복사본은 그대로다
t = (1, [2, 3])
try:
    t[0] = 9
    raise SystemExit("튜플 칸을 바꿀 수 있으면 안 된다")
except TypeError:
    pass
t[1].append(4)
assert t == (1, [2, 3, 4])                    # Q4: 칸은 못 바꾸지만 안의 리스트는 바뀐다
a = [1]
a.append([2, 3])
a.extend([4, 5])
assert a == [1, [2, 3], 4, 5]                 # Q5: append는 통째로, extend는 풀어서
# 이론 2: 일곱 메서드의 돌려주는 값
for name, args in [("append", (9,)), ("extend", ([9],)), ("insert", (0, 9)), ("remove", (9,)), ("sort", ()), ("reverse", ())]:
    items = [1, 9]
    assert getattr(items, name)(*args) is None
items = [1, 2, 3]
assert items.pop() == 3 and items.pop(0) == 1 and items == [2]
scores = [3, 1, 2]
assert sorted(scores) == [1, 2, 3] and scores == [3, 1, 2] and scores[::-1] == [2, 1, 3]
# 이론 3: 별칭, 얕은 복사
a = [1, 2, 3]
assert (a.copy() is not a) and (a[:] is not a) and (list(a) is not a)
grid = [[1, 2], [3]]
copy = grid.copy()
assert copy is not grid and copy[0] is grid[0]
# 이론 4: 내포와 언패킹
rows = [[0] * 2] * 2
rows[0][0] = 1
assert rows == [[1, 0], [1, 0]]
rows = [[0] * 2 for _ in range(2)]
rows[0][0] = 1
assert rows == [[1, 0], [0, 0]]
x, y = 1, 2
x, y = y, x
assert (x, y) == (2, 1)
try:
    x, y = (1, 2, 3)
    raise SystemExit("개수가 다르면 ValueError여야 한다")
except ValueError:
    pass
single = 5,
assert type((5)) is int and type((5,)) is tuple and type(single) is tuple and type((1, 2)) is tuple  # 이론 1: 튜플은 쉼표가 만든다
assert type(()) is tuple and [0] * 3 == [0, 0, 0]  # 이론 1: 빈 튜플은 쉼표 없이 (), 리스트 반복
grid = [[1, 2], [3]]
copy = grid.copy()
copy[1] = [7]                                 # 이론 3: 칸에 새 값을 대입하면 원본에는 보이지 않는다
assert grid == [[1, 2], [3]]
copy[0].append(9)                             # 이론 3: 칸이 가리키는 안쪽 리스트를 바꾸면 양쪽에 보인다
assert grid == [[1, 2, 9], [3]]
seen = []
for x in [4, 5]:
    seen.append(x)
assert seen == [4, 5]                         # 이론 1: for로 리스트의 항목을 차례로 돈다
a = [1]
a.append([2, 3])
assert a == [1, [2, 3]] and [1].append([2, 3]) is None   # 이론 2: 호출 뒤의 a, 호출식의 반환값은 None
a = [1]
a.extend([2, 3])
assert a == [1, 2, 3] and [1].extend([2, 3]) is None
assert sorted([1, 3, 2], reverse=True) == [3, 2, 1]       # 이론 2: reverse=True는 내림차순
print("quiz ok")
