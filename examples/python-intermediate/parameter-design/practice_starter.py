UNSET = object()


def add_marker(marker, /, *, markers=None):
    # 1. 생략하면 호출마다 목록을 만들고 마커를 추가하세요.
    return markers


def choose_owner(*, owner=UNSET):
    # 2. 생략과 명시적 None을 구분해서 문자열을 반환하세요.
    return owner


def stamp(*parts, prefix):
    # 3. parts를 연결하고 키워드로 받은 prefix를 붙이세요.
    return prefix
