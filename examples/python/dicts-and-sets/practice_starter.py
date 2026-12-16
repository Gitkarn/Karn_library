# 투표 집계 (뼈대): TODO 부분을 채우세요.
votes = ["라", "가", "나", "가", "다", "나", "가", "라"]
club_a = {"민", "수", "영", "호"}
club_b = {"수", "호", "진"}

# TODO 1: 빈 딕셔너리 tally에 votes를 돌며 후보별 득표수를 셉니다(tally[v] = tally.get(v, 0) + 1).
# TODO 2: 후보 이름 순서로 "후보: 표 수"를 한 줄씩 출력하세요(sorted(tally.items())).
# TODO 3: 가장 많이 받은 득표수를 구해(max(tally.values())) 그 후보를 출력하세요.
# TODO 4: 두 동아리 모두 가입한 사람(club_a & club_b), 동아리 A에만 가입한 사람(club_a - club_b)은 sorted로, 전체 인원(club_a | club_b)은 len으로 출력하세요.
# 도전 1: 표를 받은 후보가 몇 명인지 len(set(votes))로 확인하세요.
# 도전 2: tally.get("마")는 무엇을 돌려줄지 예측하고 확인하세요.
print(votes)
