from copy import copy, deepcopy

# Q1
first, second = [2], [2]
assert first == second and first is not second

# Q2
outer = ([1],)
outer[0].append(2)
assert outer == ([1, 2],)
try:
    outer[0] = []
except TypeError:
    pass
else:
    raise AssertionError("a tuple slot cannot be replaced")

# Q3
source = {"rows": [1]}
replica = copy(source)
replica["rows"].append(2)
assert source["rows"] == [1, 2]

# Q4
replica["rows"] = replica["rows"].copy()
replica["rows"].append(3)
assert source["rows"] == [1, 2] and replica["rows"] == [1, 2, 3]

# Q5
item = []
replica = deepcopy([item, item])
assert replica[0] is replica[1] and replica[0] is not item
cycle = []
cycle.append(cycle)
cloned = deepcopy(cycle)
assert cloned is not cycle and cloned[0] is cloned

print("퀴즈 확인 완료")
