# for, range, while, break/continue, 누적 패턴 (입력은 demo.stdin에서 온다)
total = 0  # 누적: 쌓을 이름은 반복 밖에서 시작값으로 만든다
for i in range(2, 11, 4):  # 2, 6, 10 (stop인 11은 포함되지 않는다)
    total += i  # total = total + i 와 같다
print(i, total)  # 반복 변수는 끝난 뒤에도 마지막 값으로 남는다

sentence = input("문장을 입력하세요: ")  # 단어 세기: 공백이 아닌 글자 묶음이 단어
words = 0
in_word = False  # 지금 단어 안에 있는가
for ch in sentence:
    if ch != " " and not in_word:  # 단어가 새로 시작되는 글자
        words += 1
    in_word = ch != " "
print(f"단어 {words}개, 글자 {len(sentence)}개")

money = 1000  # while: 조건이 거짓이 되면 끝난다(여기서는 반복 안에서 money를 키워 거짓으로 만든다)
days = 0
while money < 5000:
    money *= 2  # money = money * 2 와 같다
    days += 1
print(days, money)

for n in range(1, 20):  # continue는 이번 반복의 나머지를, break는 반복 전체를 끝낸다
    if n % 2 == 0:
        continue
    if n > 7:
        break
    print(n)
