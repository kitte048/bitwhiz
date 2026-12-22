#!/usr/bin/env bash
#**********************************************************************#
#  The parity tests' own test: can they fail? 'make parity' runs this  #
#  first. It runs one deck twice on the reference (the two runs must   #
#  agree: the code is deterministic), then changes ONE character or    #
#  ONE bit in a copy of each output, one output at a time, and         #
#  requires the filters of tests/compare.sh to see every change:       #
#                                                                      #
#     the results printed, a heartbeat value, a tracer value, one bit  #
#     of a history frame, one byte of a picture                        #
#                                                                      #
#  A filter that let any of these through would make the parity tests  #
#  pass on a changed answer; this stops 'make parity' if one does.     #
#**********************************************************************#
REF=${REF:?set REF to the reference executable (tests/build_reference.sh)}
REF=$(cd "$(dirname "$REF")" && pwd)/$(basename "$REF")
# The reference's own copy of the deck, as in run_parity_tests.sh: this
# tree's may use keys the reference does not know.
DECK=${DECK:-$(dirname "$(dirname "$REF")")/input/me697_double_shock_2p00.deck}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
. "$(dirname "$0")/report.sh"
. "$(dirname "$0")/compare.sh"

for r in a b; do
   mkdir -p "$TMP/$r"; cp "$DECK" "$TMP/$r/run.deck"
   (cd "$TMP/$r" && "$REF" run.deck > screen.out 2>&1) || {
      echo "parity self-test: the reference run of $DECK failed"; exit 1; }
done
a=$TMP/a; b=$TMP/b
same() {   # every filter agrees on a and b
   cmp -s <(results "$a/screen.out") <(results "$b/screen.out") &&
   cmp -s <(beats "$(ls "$a"/*.heartbeat)") <(beats "$(ls "$b"/*.heartbeat)") &&
   cmp -s <(rows "$a") <(rows "$b") &&
   cmp -s <(hbody "$a") <(hbody "$b") &&
   [ -z "$(pics_same "$a" "$b")" ]
}
# Change one character (a digit, to the next digit) on the first data
# line of a text file that matches a pattern, past column $3.
bump() {   # $1 = file, $2 = line pattern (awk), $3 = column to start at
   python3 - "$1" "$2" "$3" <<'PY'
import re, sys
f, pat, col = sys.argv[1], sys.argv[2], int(sys.argv[3])
L = open(f).read().split('\n')
for i, s in enumerate(L):
    if re.search(pat, s):
        for j in range(col, len(s)):
            if s[j].isdigit():
                L[i] = s[:j] + str((int(s[j]) + 1) % 10) + s[j+1:]
                open(f, 'w').write('\n'.join(L)); sys.exit(0)
sys.exit(1)
PY
}
# Flip one bit of a binary file at a byte offset from its end.
flip() {   # $1 = file, $2 = bytes from the end
   python3 - "$1" "$2" <<'PY'
import sys
f, k = sys.argv[1], int(sys.argv[2])
b = bytearray(open(f, 'rb').read()); b[len(b) - k] ^= 1
open(f, 'wb').write(bytes(b))
PY
}

plan 6 "parity self-test"
begin
if same; then pass "two reference runs agree"; else fail "two reference runs" "they differ"; fi

try() {    # $1 = what is changed; the change is made by the caller
   if same; then fail "$1" "the change was NOT seen"; else pass "$1 is seen"; fi
   rm -rf "$b"; cp -r "$TMP/keep" "$b"
}
cp -r "$b" "$TMP/keep"

begin; bump "$b/screen.out" '^ +[0-9]+ +[0-9.]+ ' 20 &&
   try "one digit of the results printed"
begin; bump "$(ls "$b"/*.heartbeat)" '^ +[0-9]+ +[0-9]' 15 &&
   try "one digit of a heartbeat value"
begin; bump "$(ls "$b"/*.tracers.csv)" '^[0-9 ]' 30 &&
   try "one digit of a tracer value"
begin; flip "$(ls "$b"/*.hist)" 7 && try "one bit of a history frame"
begin; flip "$(ls "$b"/*.bmp | head -1)" 9 && try "one byte of a picture"

summary "every change seen"
