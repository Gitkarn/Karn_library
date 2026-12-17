import numpy as np

rng = np.random.default_rng(5)
faces = np.arange(1, 7)

mu, sigma = faces.mean(), faces.std()  # std()의 기본 ddof=0: 여섯 값이 모집단 전체이므로 맞다
print(f"{mu} {sigma:.4f} {sigma / 5:.4f}")

m25 = rng.integers(1, 7, size=(20_000, 25)).mean(axis=1)  # 크기 25 표본평균 20000개
print(abs(m25.mean() - mu) < 0.02, abs(m25.std() - sigma / 5) < 0.02)  # 값은 찍지 않고 이론값 근처인지만 본다

m100 = rng.integers(1, 7, size=(20_000, 100)).mean(axis=1)  # 크기를 4배로 하면 표준오차는 절반
print(abs(m100.std() - sigma / 10) < 0.01)

print(abs((abs(m25 - mu) < 2 * sigma / 5).mean() - 0.95) < 0.02)  # 도전: 정규에 가까워 약 0.95
