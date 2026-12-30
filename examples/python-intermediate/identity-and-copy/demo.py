from copy import copy, deepcopy

board = {"lanes": ["todo"]}
alias = board
shallow = copy(board)
snapshot = deepcopy(board)

print("동일성:", alias is board, shallow is board)
print("처음 값:", shallow == board, snapshot == board)

shallow["lanes"].append("doing")
print("얕은 복사 뒤:", board["lanes"])
print("스냅샷:", snapshot["lanes"])

# 공유된 목록을 새 목록으로 교체한 뒤에 편집한다.
shallow["lanes"] = shallow["lanes"].copy()
shallow["lanes"].append("done")
print("복구 뒤 원본:", board["lanes"])
print("복구 뒤 편집본:", shallow["lanes"])
