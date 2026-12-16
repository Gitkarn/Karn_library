items = [("쌀", 12000), ("우유", 2500), ("빵", 3000)]


def discounted(price, percent=10):
    """가격에서 percent %를 뺀 정수 가격을 돌려준다."""
    return price * (100 - percent) // 100


for name, price in items:
    print(f"{name}: {discounted(price)}원")
print("쌀 20%:", discounted(12000, percent=20))

cheap_first = sorted(items, key=lambda item: item[1])
print([name for name, price in cheap_first])


def cheapest(items):
    return min(items, key=lambda item: item[1])[0]


print(cheapest(items))


# 도전 1
def show_total(prices):
    print("합계:", sum(prices))


total = show_total([discounted(price) for name, price in items])
print(total)
