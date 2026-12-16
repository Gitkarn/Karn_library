# 딕셔너리와 집합: 키로 찾기, 순회, 빈도 세기, 집합 연산, 중복 제거
prices = {"사과": 1200, "우유": 2500}
prices["빵"] = 3000  # 새 키를 넣는다
prices["사과"] = 1500  # 있는 키의 값을 바꾼다(순서는 그대로)
print(prices, len(prices), "우유" in prices)
print(prices.get("차"), prices.get("차", 0))  # 없는 키는 None 또는 기본값, prices["차"]는 KeyError
for name, price in prices.items():  # 05강의 언패킹으로 키와 값을 함께 받는다
    print(name, price)

try:
    {[1, 2]: "x"}  # 리스트는 키가 될 수 없다
except TypeError as e:
    print(type(e).__name__)

words = ["the", "cat", "and", "the", "dog", "and", "the", "bird"]
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1  # 빈도 세기: 처음이면 0에서 시작
print(sorted(counts.items()))  # (키, 값) 쌍을 키 순서로

tags = ["b", "a", "b", "c", "a"]
print(sorted(set(tags)), list(dict.fromkeys(tags)))  # 중복 제거: 정렬 / 처음 나온 순서

left = {"사과", "배", "귤"}
right = {"배", "귤", "포도"}
print(sorted(left | right), sorted(left & right), sorted(left - right))
empty = {}  # 빈 중괄호는 딕셔너리다. 빈 집합은 set()
print(type(empty).__name__, type(set()).__name__)
