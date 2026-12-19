#!/usr/bin/env bash
#**********************************************************************#
#  Release tests: the optimized build must give the debug build's      #
#  answer, bit for bit. 'make release' runs this; by hand, from the    #
#  bitwhiz folder, after 'make' and 'make release':                    #
#                                                                      #
#     ./tests/run_release_tests.sh                                     #
#                                                                      #
#  Each deck below is run once on each build (one thread). A deck      #
#  passes if everything the release build prints from section 6 on,    #
#  every heartbeat line, every tracer row and the history file (byte   #
#  for byte) are IDENTICAL to the debug build's. Left out, as in the   #
#  OpenMP tests: the clock times, and the lines that name the build    #
#  itself (version, built, flags, and the history file's text block),  #
#  which are meant to differ. The pictures (section 9) must be the     #
#  same files, byte for byte.                                          #
#                                                                      #
#  Why identical, not "close": the two builds differ only in checks    #
#  and optimization, never in arithmetic (Makefile, NOTES at RFLAGS:   #
#  -ffp-contract=off, no -ffast-math). A difference in the last digit  #
#  means a flag changed the arithmetic, or the code reads something    #
#  it never set (the debug build fills those with NaN).                #
#                                                                      #
#  One line per deck as it finishes, with a counter (tests/report.sh). #
#**********************************************************************#
DEBUG=${DEBUG:-./bin/bitwhiz}
RELEASE=${RELEASE:-./bin/bitwhiz_release}
DEBUG=$(cd "$(dirname "$DEBUG")" && pwd)/$(basename "$DEBUG")         # absolute
RELEASE=$(cd "$(dirname "$RELEASE")" && pwd)/$(basename "$RELEASE")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
. "$(dirname "$0")/report.sh"

DECKS="input/me697_double_shock_2p00.deck
tests/decks/ok_setup_counter.deck
tests/decks/ok_plate_spall.deck
tests/decks/ok_method_rs.deck
tests/decks/ok_method_rs_order1.deck
tests/decks/ok_profile_hist.deck
tests/decks/ok_temperature.deck
tests/decks/ok_temperature_rs.deck
tests/decks/ok_hvrb.deck
tests/decks/ok_hvrb_rs.deck
tests/decks/ok_tcas.deck
tests/decks/ok_tcas_rs.deck
tests/decks/ok_ffire.deck
tests/decks/ok_ffire_rs.deck
tests/decks/ok_sign.deck
tests/decks/ok_sign_rs.deck
tests/decks/ok_halo.deck
tests/decks/ok_halo_rs.deck
tests/decks/ok_claude.deck
tests/decks/ok_claude_rs.deck"

plan $(echo "$DECKS" | wc -w | tr -d ' ') "release tests"

# The filters (results, beats, rows, hbody, pics_same) are shared with
# the parity tests: tests/compare.sh.
. "$(dirname "$0")/compare.sh"

for deck in $DECKS; do
   begin
   name=$(basename "$deck" .deck)
   ok=1
   for b in debug release; do
      d="$TMP/$name/$b"; mkdir -p "$d"
      [ $b = debug ] && exe=$DEBUG || exe=$RELEASE
      # One thread, so this compares the builds and nothing else.
      awk '
         tolower($0) ~ /^[ \t]*num_threads[ \t]*=/ { next }
         { print }
         tolower($0) ~ /^[ \t]*begin[ \t]+run[ \t]*(#.*)?$/ { print "  num_threads = 1" }
      ' "$deck" > "$d/run.deck"
      if ! (cd "$d" && "$exe" run.deck > screen.out 2>&1); then
         [ $ok -eq 1 ] && fail "$deck" "the $b build's run did not finish"; ok=0
      fi
   done
   [ $ok -eq 1 ] || continue
   a="$TMP/$name/debug"; b="$TMP/$name/release"
   if ! grep -q 'optimized' "$b/screen.out"; then
      fail "$deck" "the release executable does not say it is optimized"; continue
   fi
   if ! diff <(results "$a/screen.out") <(results "$b/screen.out") > "$b/diff"; then
      fail "$deck" "the release build prints different results:"
      head -4 "$b/diff" | detail; continue
   fi
   if ! diff <(beats "$(ls "$a"/*.heartbeat)") <(beats "$(ls "$b"/*.heartbeat)") > "$b/diff"; then
      fail "$deck" "the release build's heartbeat differs:"
      head -4 "$b/diff" | detail; continue
   fi
   if ! diff <(rows "$a") <(rows "$b") > "$b/diff"; then
      fail "$deck" "the release build's tracer file differs:"
      head -4 "$b/diff" | cut -c1-120 | detail; continue
   fi
   if ! cmp -s <(hbody "$a") <(hbody "$b"); then
      fail "$deck" "the release build's history file differs"; continue
   fi
   bad=$(pics_same "$a" "$b")
   if [ -n "$bad" ]; then
      fail "$deck" "the release build's pictures: $bad"; continue
   fi
   pass "$deck"
done

summary "debug and release, bit for bit"
