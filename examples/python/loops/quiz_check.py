# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
assert (5 > 3 > 1) is True                    # Q1: A (03강의 이어 쓴 비교)
out = []
for i in range(2, 8, 3):
    out.append(i)
assert out == [2, 5]                          # Q2: B
total = 0
for k in range(1, 6):
    if k == 3:
        continue
    total += k
assert total == 12                            # Q3: 12
n, steps = 5, 0                               # Q4: n이 줄지 않으면 조건이 계속 참이다(100번에서 강제로 멈춘다)
while n > 0 and steps < 100:
    steps += 1
assert n == 5 and steps == 100
n = 5
while n > 0:                                  # Q4: n -= 1을 넣으면 끝난다
    n -= 1
assert n == 0
assert sum(range(1, 5)) == 10 and sum(range(1, 5 + 1)) == 15  # Q5: stop은 포함되지 않는다
assert list(range(3)) == [0, 1, 2] and list(range(1, 4)) == [1, 2, 3]  # 이론 1
for i in range(3):
    i = i * 10
assert i == 20                                # 이론 1: 마지막 대입의 값이 남는다
out = []
for i in range(3):
    out.append(i)
assert i == 2 and out == [0, 1, 2]            # 이론 1: 재대입이 다음 반복에 영향을 주지 않는다
count = 0
for ch in "banana":
    if ch == "a":
        count += 1
assert count == 3                             # 이론 3: 개수 세기
best = 0
for v in (3, 9, 4):
    if v > best:
        best = v
assert best == 9                              # 이론 3: 최댓값 누적
print("quiz ok")
