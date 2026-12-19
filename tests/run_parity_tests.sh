#!/usr/bin/env bash
#**********************************************************************#
#  Parity tests: this build must give a pinned reference release's     #
#  answer, bit for bit, on every deck bitwhiz ships and tests. 'make   #
#  parity' runs this; by hand, from the bitwhiz folder, after 'make    #
#  release' and tests/build_reference.sh:                              #
#                                                                      #
#     REF=build/reference/v1.9.2/bin/bitwhiz_release \                 #
#        ./tests/run_parity_tests.sh                                   #
#                                                                      #
#  The decks are the reference's own, from its tree under              #
#  build/reference/ (a newer deck may use keys the reference does not  #
#  know). Every deck in its input/ and every tests/decks/ok_*.deck     #
#  runs once on each executable (one thread) and passes if the         #
#  results printed from section 6 on, every heartbeat line, every      #
#  tracer row, the history file and the pictures are IDENTICAL         #
#  (tests/compare.sh: only build names and clock times are left        #
#  out). Every tests/decks/bad_*.deck must stop with the same exit     #
#  status and the same messages.                                       #
#                                                                      #
#  This is the gate of the v2 branch (doc/design/v2.md): a change that #
#  is meant to change no answer must pass it. A change that is meant   #
#  to change answers says so, and moves the reference on purpose.      #
#**********************************************************************#
REF=${REF:?set REF to the reference executable (tests/build_reference.sh)}
NEW=${NEW:-./bin/bitwhiz_release}
REF=$(cd "$(dirname "$REF")" && pwd)/$(basename "$REF")      # absolute
REFTREE=${REFTREE:-$(dirname "$(dirname "$REF")")}            # its files
NEW=$(cd "$(dirname "$NEW")" && pwd)/$(basename "$NEW")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
. "$(dirname "$0")/report.sh"
. "$(dirname "$0")/compare.sh"

OK=$(cd "$REFTREE" && ls input/*.deck tests/decks/ok_*.deck)
BAD=$(cd "$REFTREE" && ls tests/decks/bad_*.deck)
plan $(echo $OK $BAD | wc -w | tr -d ' ') "parity tests"

# A deck as run here: one thread, so this compares the code and nothing
# else (the OpenMP tests compare the threads).
one_thread() {   # $1 = deck, $2 = copy to write
   awk '
      tolower($0) ~ /^[ \t]*num_threads[ \t]*=/ { next }
      { print }
      tolower($0) ~ /^[ \t]*begin[ \t]+run[ \t]*(#.*)?$/ { print "  num_threads = 1" }
   ' "$1" > "$2"
}
# What a stopped run said: from the input deck section on, without
# clock times.
said() {         # $1 = screen output
   awk '/ 2\. Input deck/ {on=1} on' "$1" |
      grep -vE 'run end|wall clock|CPU time|Wall time'
}

for deck in $OK; do
   begin
   name=$(basename "$deck" .deck)
   ok=1
   for b in ref new; do
      d="$TMP/$name/$b"; mkdir -p "$d"
      [ $b = ref ] && exe=$REF || exe=$NEW
      one_thread "$REFTREE/$deck" "$d/run.deck"
      if ! (cd "$d" && "$exe" run.deck > screen.out 2>&1); then
         [ $ok -eq 1 ] && fail "$deck" "the $b run did not finish"; ok=0
      fi
   done
   [ $ok -eq 1 ] || continue
   a="$TMP/$name/ref"; b="$TMP/$name/new"
   if ! diff <(results "$a/screen.out") <(results "$b/screen.out") > "$b/diff"; then
      fail "$deck" "the results printed differ:"; head -4 "$b/diff" | detail; continue
   fi
   if ! diff <(beats "$(ls "$a"/*.heartbeat)") <(beats "$(ls "$b"/*.heartbeat)") > "$b/diff"; then
      fail "$deck" "the heartbeat differs:"; head -4 "$b/diff" | detail; continue
   fi
   if ! diff <(rows "$a") <(rows "$b") > "$b/diff"; then
      fail "$deck" "the tracer file differs:"; head -4 "$b/diff" | cut -c1-120 | detail; continue
   fi
   if ! cmp -s <(hbody "$a") <(hbody "$b"); then
      fail "$deck" "the history file differs"; continue
   fi
   bad=$(pics_same "$a" "$b")
   if [ -n "$bad" ]; then
      fail "$deck" "the pictures: $bad"; continue
   fi
   pass "$deck"
done

for deck in $BAD; do
   begin
   name=$(basename "$deck" .deck)
   for b in ref new; do
      d="$TMP/$name/$b"; mkdir -p "$d"
      [ $b = ref ] && exe=$REF || exe=$NEW
      cp "$REFTREE/$deck" "$d/run.deck"
      (cd "$d" && "$exe" run.deck > screen.out 2>&1); echo $? > "$d/status"
   done
   a="$TMP/$name/ref"; b="$TMP/$name/new"
   if ! cmp -s "$a/status" "$b/status"; then
      fail "$deck" "exit status $(cat "$a/status") (reference) and $(cat "$b/status")"; continue
   fi
   if ! diff <(said "$a/screen.out") <(said "$b/screen.out") > "$b/diff"; then
      fail "$deck" "the messages differ:"; head -4 "$b/diff" | detail; continue
   fi
   pass "$deck"
done

summary "this build and the reference, bit for bit"
