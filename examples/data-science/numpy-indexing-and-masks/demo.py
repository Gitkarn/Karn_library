# 인덱싱, 슬라이싱, 불리언 마스크, 뷰와 복사
import numpy as np

a = np.arange(12).reshape(3, 4)  # 3행 4열
print(a[1, 2], a[-1, -1], a[1])  # 원소 하나는 a[행, 열], a[1]은 한 행
print(a[:, 1], a[:, 1].shape, a[:, 1:2].shape)  # 정수로 고른 축은 사라지고, 슬라이스로 고른 축은 남는다
print(a[0:2, 1:3])  # 행 0~1, 열 1~2 (끝은 포함하지 않는다)
print(a[:, 5:].shape)  # 범위를 벗어난 슬라이스는 오류 없이 빈 결과

rows = a[[2, 0]]  # 정수 목록으로 고르면(팬시 인덱싱) 복사
big = a[a > 6]  # 불리언 마스크로 꺼내도 복사(결과는 1차원)
print(rows, big, np.shares_memory(a, rows), np.shares_memory(a, big))
rows[0, 0] = -1
print(a[2, 0])  # 복사본을 고쳐도 원본은 그대로

part = a[0:2, 1:3]  # 슬라이스는 뷰
part[0, 0] = 99
print(a[0, 1], np.shares_memory(a, part))  # 원본도 바뀌었다

scores = np.array([72, 85, 90, 64, 58, 77])
passed = scores >= 70  # 비교는 요소별이라 bool 배열(마스크)이 나온다
print(passed, passed.sum(), passed.any(), passed.all())
print(scores[passed], scores[(scores >= 70) & (scores < 90)])  # 조건 둘은 &로, 각각 괄호로 묶는다
scores[scores < 60] = 60  # 마스크에 대입하면 원본이 제자리에서 바뀐다
print(scores)
print(a[a[:, 0] > 3])  # 첫 열이 3보다 큰 행만
try:
    if scores == 60:  # 원소가 여럿인 배열을 참/거짓 하나로 볼 수 없다
        pass
except ValueError as e:  # 메시지는 버전마다 달라 이름만 찍는다
    print(type(e).__name__)
