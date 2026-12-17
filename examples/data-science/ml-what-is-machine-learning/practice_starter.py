# 분리와 기준선 (뼈대): TODO 부분을 채우세요.
import numpy as np

spam = np.array([0, 0, 1, 0, 0, 1, 0, 0, 1, 1])  # 스팸이면 1

def split_indices(n, seed):  # permutation으로 섞은 번호를 앞 60%, 다음 20%, 마지막 20%로 나눈다
    perm = np.random.default_rng(seed).permutation(n)
    # TODO 1: n = 10일 때 6, 2, 2개씩 훈련·검증·테스트 번호 배열 세 개를 돌려주세요(n이 달라도 60%·20%·나머지).
    return perm, perm[:0], perm[:0]

def majority(y):  # 가장 많은 레이블(같으면 작은 쪽)
    # TODO 2: np.bincount와 argmax로 int를 돌려주세요.
    return 0

# TODO 3: split_indices(10, 0)의 세 배열이 서로 겹치지 않고 합치면 0~9 전체인지 assert로 검사한 뒤 "분리 통과"를 출력하세요.
# TODO 4: 전체 레이블에서 다수결 레이블과 그 정확도(다수결과 같은 레이블의 비율)를 찍으세요.
# 도전: 시드 0~99에서 훈련 평균 예측기의 테스트 MSE가 테스트 분산 이상임을 시드 0~99 각각에서 assert하고 "도전 통과"를 찍으세요
#       (레이블은 아래 price를 쓰세요).
price = np.array([1.4, 1.8, 2.0, 2.5, 2.7, 3.1, 3.5, 4.0, 4.3, 4.8])
print(split_indices(10, 0)[0].shape, majority(spam))
