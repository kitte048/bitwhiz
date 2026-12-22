#!/usr/bin/env bash
#**********************************************************************#
#  heartbeat_every tests. 'make test' runs this; by hand, from the     #
#  bitwhiz folder, after 'make':                                       #
#                                                                      #
#     ./tests/run_heartbeat_tests.sh                                   #
#                                                                      #
#  Each deck below runs twice: as it is (a heartbeat line every cycle) #
#  and with heartbeat_every = 7. Only the heartbeat may differ:        #
#                                                                      #
#   - the results printed, the tracer file (whose mesh totals are      #
#     computed when a row is due, not when a heartbeat line is), the   #
#     history file and the pictures are identical (tests/compare.sh);  #
#   - the heartbeat's lines are those of every 7th cycle and the last, #
#     each identical to the every-cycle line of its cycle (wall clock  #
#     aside); its event lines (tensile, spall, void) are the same; and #
#     its header says "# every   : 7 cycles".                          #
#                                                                      #
#  One line per test as it finishes, with a counter (tests/report.sh). #
#**********************************************************************#
BIN=${BIN:-./bin/bitwhiz}
BIN=$(cd "$(dirname "$BIN")" && pwd)/$(basename "$BIN")    # absolute
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
. "$(dirname "$0")/report.sh"
. "$(dirname "$0")/compare.sh"
N=7

DECKS="input/me697_double_shock_2p00.deck
tests/decks/ok_plate_spall.deck
tests/decks/ok_method_rs.deck
tests/decks/ok_hvrb.deck"

plan $(echo "$DECKS" | wc -w | tr -d ' ') "heartbeat tests"

# The heartbeat's cycle lines, without the wall column, every Nth cycle
# and the last (from an every-cycle heartbeat), or all of them.
cycles() {   # $1 = heartbeat file, $2 = N (0: all)
   awk -v n="$2" '/^#/ {next}
      { $NF = ""; m++; line[m] = $0; c[m] = $1 }
      END { for (i = 1; i <= m; i++)
               if (n == 0 || c[i] % n == 0 || i == m) print line[i] }' "$1"
}
events() { grep -E '^# (tensile|spall|void)' "$1"; }

for deck in $DECKS; do
   begin
   name=$(basename "$deck" .deck)
   a="$TMP/$name/every1"; b="$TMP/$name/every$N"
   mkdir -p "$a" "$b"
   # The deck without a heartbeat_every of its own: every cycle.
   grep -viE '^[ 	]*heartbeat_every[ 	]*=' "$deck" > "$a/run.deck"
   awk -v n=$N '{ print }
      tolower($0) ~ /^[ \t]*begin[ \t]+output[ \t]*(#.*)?$/ {
         print "  heartbeat_every = " n }' "$a/run.deck" > "$b/run.deck"
   if ! grep -q "heartbeat_every = $N" "$b/run.deck"; then
      fail "$deck" "no Output block to put heartbeat_every in"; continue
   fi
   ok=1
   for d in "$a" "$b"; do
      (cd "$d" && "$BIN" run.deck > screen.out 2>&1) || {
         [ $ok -eq 1 ] && fail "$deck" "a run did not finish"; ok=0; }
   done
   [ $ok -eq 1 ] || continue
   ha=$(ls "$a"/*.heartbeat); hb=$(ls "$b"/*.heartbeat)
   if ! cmp -s <(results "$a/screen.out") <(results "$b/screen.out"); then
      fail "$deck" "the results printed differ"; continue
   fi
   if ! diff <(rows "$a") <(rows "$b") > "$b/diff"; then
      fail "$deck" "the tracer file differs:"; head -4 "$b/diff" | cut -c1-120 | detail; continue
   fi
   if ! cmp -s <(hbody "$a") <(hbody "$b"); then
      fail "$deck" "the history file differs"; continue
   fi
   bad=$(pics_same "$a" "$b")
   if [ -n "$bad" ]; then fail "$deck" "the pictures: $bad"; continue; fi
   if ! diff <(cycles "$ha" $N) <(cycles "$hb" 0) > "$b/diff"; then
      fail "$deck" "the heartbeat's lines are not every ${N}th cycle's:"
      head -4 "$b/diff" | detail; continue
   fi
   if ! diff <(events "$ha") <(events "$hb") > "$b/diff"; then
      fail "$deck" "the heartbeat's event lines differ:"; head -4 "$b/diff" | detail; continue
   fi
   if ! grep -q "^# every   : $N cycles" "$hb"; then
      fail "$deck" "the heartbeat's header does not say every $N cycles"; continue
   fi
   pass "$deck"
done

summary "heartbeat_every = $N: only the heartbeat thins"
