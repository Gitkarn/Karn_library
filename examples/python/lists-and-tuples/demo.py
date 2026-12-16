# 리스트와 튜플: 변경 메서드, 별칭과 복사, 내포, 언패킹
cart = ["사과", "우유"]
cart.append("계란")  # 끝에 하나 붙인다. 리스트를 제자리에서 바꾸고 None을 돌려준다
cart.extend(["쌀", "차"])  # 나열의 항목을 하나씩 붙인다
cart.insert(1, "빵")  # 1번 자리에 끼운다
taken = cart.pop()  # 마지막 항목을 빼내 돌려준다
cart.remove("우유")  # 처음 나오는 "우유"를 지운다
print(cart, taken, len(cart))

scores = [72, 95, 88]
ranked = sorted(scores, reverse=True)  # 새 리스트를 돌려주고 scores는 그대로다
result = scores.sort()  # scores 자체를 정렬하고 None을 돌려준다
print(ranked, scores, result)

a = [1, 2, 3]
b = a  # 복사가 아니라 같은 리스트에 이름 하나를 더 붙인다
c = a.copy()  # 바깥 리스트만 새로 만드는 얕은 복사
a.append(4)
print(b, c, a is b, a is c)

grid = [[1, 2], [3]]
shallow = grid.copy()
shallow[0].append(9)  # 안쪽 리스트는 두 바깥 리스트가 함께 가리킨다
print(grid, shallow[0] is grid[0])

odd_squares = [n * n for n in range(1, 6) if n % 2 == 1]  # 리스트 내포
print(odd_squares)

x, y = (3, 4)  # 언패킹: 튜플의 항목을 이름 둘에 붙인다
x, y = y, x  # 오른쪽 튜플을 먼저 만든 뒤 붙이므로 맞바뀐다
print(x, y)
point = (3, 4)
try:
    point[0] = 9  # 튜플은 칸을 바꿀 수 없다
except TypeError as e:
    print(type(e).__name__)
