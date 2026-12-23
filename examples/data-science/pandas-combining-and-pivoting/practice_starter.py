import pandas as pd

morning = pd.DataFrame({
    "session": ["am", "am"], "member_id": ["M1", "M2"], "minutes": [20, 25],
})
afternoon = pd.DataFrame({
    "session": ["pm", "pm", "pm"], "member_id": ["M1", "M1", "M3"],
    "minutes": [30, 50, 15],
})
members = pd.DataFrame({"member_id": ["M1", "M2"], "team": ["A", "B"]})

# TODO 1: 오전·오후 로그를 쌓고 행 수와 시간 합계를 출력한다.
# TODO 2: validate="many_to_one"으로 팀 정보를 left 병합하고 미등록 회원 번호를 출력한다.
# TODO 3: 팀과 시간대별 평균을 피벗으로 출력한다. 미등록 팀은 Unknown으로 표시한다.
