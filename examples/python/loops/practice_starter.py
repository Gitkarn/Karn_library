# 자릿수 합 계산기 (뼈대): TODO 부분을 채우세요. 입력은 practice_starter.stdin에서 옵니다.
number = int(input("양의 정수를 입력하세요: "))

n = number  # 반복에서 n을 줄여 갈 것이므로 원래 값은 number에 남겨 둔다
digit_sum = 0
# TODO 1: while n > 0 동안 마지막 자리(n % 10)를 digit_sum에 더하고 n을 10으로 나눈 몫(n //= 10)으로 줄이세요.
print(f"{number}의 자릿수 합: {digit_sum}")

# TODO 2: str(number)의 글자를 for로 하나씩 보며 int(ch)를 total에 더하는 방법으로도 구해 출력하세요.
# 도전 1: 자릿수가 몇 개인지 세어 출력해 보세요.
# 도전 2: TODO 1에서 n //= 10 줄을 빼면 어떻게 될지 예측하세요(실행하지 마세요).
