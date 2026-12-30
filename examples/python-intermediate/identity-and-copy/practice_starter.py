from copy import deepcopy

labels = ["draft"]
book = {"left": labels, "right": labels}

# 1. 바깥 매핑만 복사하고 left가 공유되는지 확인하세요.
# 2. left만 분리한 편집본을 만들어 "review"를 추가하세요.
# 3. 원본을 깊이 복사하고 사본 안의 공유 관계를 확인하세요.
