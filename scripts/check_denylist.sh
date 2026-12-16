#!/bin/sh
# 로컬 전용: 스테이징된 diff의 추가된 줄에서 금칙어를 검사한다. CI에서 사용하지 않는다.
# 금칙어 파일은 저장소 밖($KARN_DENYLIST, 없으면 ~/.config/karn/denylist.txt)에 둔다.
# 일치한 용어는 출력하지 않고 파일명과 줄 번호만 출력한다.
set -eu

list=${KARN_DENYLIST:-$HOME/.config/karn/denylist.txt}
if [ ! -f "$list" ]; then
    echo "check_denylist: 금칙어 파일이 없어 검사를 건너뜁니다 ($list)" >&2
    exit 0
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# 빈 줄과 # 주석을 제외한다. 빈 패턴은 grep -F에서 모든 줄과 일치하기 때문이다.
tr -d '\r' < "$list" | grep -v -e '^[[:space:]]*$' -e '^#' > "$tmp/patterns" || true
if [ ! -s "$tmp/patterns" ]; then
    echo "check_denylist: 금칙어 파일에 유효한 항목이 없어 검사를 건너뜁니다 ($list)" >&2
    exit 0
fi

# 추가된 줄을 내용(content)과 위치(meta: 파일:줄번호)로 나누어 같은 줄 번호로 저장한다.
git -c core.quotepath=off diff --cached -U0 --no-color --diff-filter=ACMR | awk -v c="$tmp/content" -v m="$tmp/meta" '
    /^diff --git / { hdr = 1; next }
    hdr && /^\+\+\+ / { f = $0; sub(/^\+\+\+ (b\/)?/, "", f); sub(/\t$/, "", f); next }
    /^@@ / {
        hdr = 0
        s = $3; sub(/^\+/, "", s); sub(/,.*/, "", s); n = s + 0
        next
    }
    !hdr && /^\+/ {
        print substr($0, 2) > c
        print f ":" n > m
        n++
    }
'
[ -f "$tmp/content" ] || exit 0

grep -F -i -n -f "$tmp/patterns" "$tmp/content" | sed 's/:.*//' > "$tmp/hits" || true
if [ ! -s "$tmp/hits" ]; then
    exit 0
fi

echo "check_denylist: 금칙어와 일치하는 추가 줄이 있습니다 (용어는 출력하지 않음):" >&2
awk 'NR == FNR { hit[$1] = 1; next } FNR in hit { print "  " $0 }' "$tmp/hits" "$tmp/meta" >&2
exit 1
