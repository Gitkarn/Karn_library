#!/bin/sh
# 로컬 전용: 스테이징된 diff의 추가된 줄과 파일 경로에서 금칙어를 검사한다. CI에서 사용하지 않는다.
# 금칙어 파일은 저장소 밖($KARN_DENYLIST, 없으면 ~/.config/karn/denylist.txt)에 둔다.
# 일치한 용어와 목록 경로는 출력하지 않는다. 본문 일치는 파일:줄번호만, 경로 자체가 일치하면 경로도 숨기고 건수만 출력한다.
# 종료 코드: 0 통과(목록 없음 포함), 1 일치, 2 검사 자체의 오류.
set -eu

list=${KARN_DENYLIST:-$HOME/.config/karn/denylist.txt}
if [ ! -f "$list" ]; then
    echo "check_denylist: 금칙어 목록이 없어 검사를 건너뜁니다" >&2
    exit 0
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail() { echo "check_denylist: $1" >&2; exit 2; }

# grep -F -i -n -f: 일치 0, 미일치 1, 오류 2 이상. 미일치만 정상으로 취급한다.
scan() { # scan <대상 파일> <출력 파일>
    rc=0
    grep -a -F -i -n -f "$tmp/patterns" "$1" > "$2" || rc=$?
    [ "$rc" -le 1 ] || fail "검사 중 오류가 발생했습니다 (grep)"
}

# 목록을 읽고 빈 줄과 # 주석을 제외한다. 빈 패턴은 grep -F에서 모든 줄과 일치하기 때문이다.
tr -d '\r' 2>/dev/null < "$list" > "$tmp/raw" || fail "금칙어 목록을 읽을 수 없습니다"
rc=0
grep -v -e '^[[:space:]]*$' -e '^#' "$tmp/raw" > "$tmp/patterns" || rc=$?
[ "$rc" -le 1 ] || fail "금칙어 목록을 처리할 수 없습니다"
if [ ! -s "$tmp/patterns" ]; then
    echo "check_denylist: 금칙어 목록에 유효한 항목이 없어 검사를 건너뜁니다" >&2
    exit 0
fi

# 입력 수집: 실패하면 검사하지 않은 채 통과시키지 않고 중단한다.
git -c core.quotepath=off diff --cached -U0 --no-color --diff-filter=ACMR > "$tmp/diff" || fail "스테이징된 diff를 읽을 수 없습니다"
git -c core.quotepath=off diff --cached --name-only -z --diff-filter=ACMR > "$tmp/names0" || fail "스테이징된 파일 목록을 읽을 수 없습니다"
tr '\0' '\n' < "$tmp/names0" > "$tmp/names" || fail "스테이징된 파일 목록을 처리할 수 없습니다"

# 추가된 줄을 같은 줄 번호로 정렬된 세 파일(내용·경로·줄번호)로 나눈다.
: > "$tmp/content"; : > "$tmp/path"; : > "$tmp/lineno"
awk -v c="$tmp/content" -v p="$tmp/path" -v l="$tmp/lineno" '
    /^diff --git / { hdr = 1; next }
    hdr && /^\+\+\+ / { f = $0; sub(/^\+\+\+ (b\/)?/, "", f); sub(/\t$/, "", f); next }
    /^@@ / {
        hdr = 0
        s = $3; sub(/^\+/, "", s); sub(/,.*/, "", s); n = s + 0
        next
    }
    !hdr && /^\+/ {
        print substr($0, 2) > c
        print f > p
        print n > l
        n++
    }
' "$tmp/diff" || fail "diff를 분석할 수 없습니다"

scan "$tmp/content" "$tmp/hit_content"
scan "$tmp/path" "$tmp/hit_path"
scan "$tmp/names" "$tmp/hit_names"

if [ ! -s "$tmp/hit_content" ] && [ ! -s "$tmp/hit_names" ]; then
    exit 0
fi

echo "check_denylist: 금칙어와 일치하는 항목이 있습니다 (용어는 출력하지 않음):" >&2
# 본문 일치: 경로 자체가 일치한 파일은 경로를 숨기고 건수만 센다.
awk -v hc="$tmp/hit_content" -v hp="$tmp/hit_path" -v pf="$tmp/path" -v lf="$tmp/lineno" -v hn="$tmp/hit_names" '
    BEGIN {
        while ((getline x < hc) > 0) { split(x, a, ":"); hit[a[1]] = 1 }
        while ((getline x < hp) > 0) { split(x, a, ":"); bad[a[1]] = 1 }
        while ((getline x < hn) > 0) names++
        i = 0
        while ((getline p < pf) > 0) {
            i++; getline n < lf
            if (!(i in hit)) continue
            if (i in bad) hidden++
            else print "  " p ":" n
        }
        if (names) print "  <경로 숨김>: 경로가 금칙어와 일치하는 파일 " names "개"
        if (hidden) print "  <경로 숨김>: 해당 경로 파일의 본문 일치 줄 " hidden "개"
    }
' >&2 || fail "결과를 출력할 수 없습니다"
exit 1
