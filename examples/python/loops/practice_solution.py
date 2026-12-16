number = int(input("양의 정수를 입력하세요: "))

n = number
digit_sum = 0
while n > 0:
    digit_sum += n % 10  # 마지막 자리
    n //= 10  # n = n // 10: 마지막 자리를 버린다
print(f"{number}의 자릿수 합: {digit_sum}")

# 방법 2: 문자열로 바꿔 글자를 하나씩 본다
total = 0
for ch in str(number):
    total += int(ch)
print(f"for로 구한 합: {total}")

# 도전 1: 자릿수 세기 (n을 다시 처음 값으로 되돌려 시작한다)
count = 0
n = number
while n > 0:
    count += 1
    n //= 10
print(f"{count}자리")

# 도전 2: n //= 10 줄이 없으면 n이 줄지 않아 n > 0이 계속 참이므로 반복이 끝나지 않는다
