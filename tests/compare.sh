#**********************************************************************#
#  The filters that compare two runs of the same deck, shared by the   #
#  release tests (debug against release build) and the parity tests    #
#  (this build against a pinned reference release). Sourced, not run:  #
#                                                                      #
#     . "$(dirname "$0")/compare.sh"                                   #
#                                                                      #
#     results FILE     the screen output from section 6 on, without    #
#                      the clock times and section 8 (file sizes)      #
#     beats FILE       the heartbeat, without time stamps, build lines #
#                      and the wall-clock column                       #
#     rows DIR         the tracer file, without its trailer's clock    #
#                      and build lines                                 #
#     hbody DIR        the history file without its text block         #
#     pics_same A B    the pictures, byte for byte; prints the first   #
#                      difference, if any                              #
#                                                                      #
#  What is left out is only what names a build or reads a clock; every #
#  number a run computes is compared exactly.                          #
#**********************************************************************#
# The three filters below are the OpenMP tests' (run_omp_tests.sh).
# Everything printed from section 6 on, without the clock times and
# without section 8 (the files' sizes on disk: the files hold build and
# clock lines, which are meant to differ).
results() {   # $1 = screen output
   awk '/ 6\. Initialization/ {on=1} / 8\. Output files/ {on=0}
        / 9\. Pictures/ {on=1} /run end/ {on=0} on' "$1" |
      grep -vE 'Wall time|wall clock|CPU time|Threads in the time loop'
}
# The heartbeat, without time stamps, build lines and the wall column.
beats() {     # $1 = heartbeat file
   grep -vE '^# (started|ended|version|built|flags)' "$1" |
      awk '/^#/ {print; next} {$NF=""; print}'
}
# The tracer file, without the trailer's time stamps, build lines and
# wall time (and with no file at all, nothing).
rows() {      # $1 = folder of one run
   f=$(ls "$1"/*.tracers.csv 2>/dev/null) || return 0
   grep -vE '^# (started|ended|version|built|flags|cycles)' "$f"
}

# The history file without its text block (build lines and clock
# times, which differ between any two runs): bytes 0 to header_bytes -
# text_bytes, then every frame. No file, no output.
hbody() {     # $1 = folder of one run
   f=$(ls "$1"/*.hist 2>/dev/null) || return 0
   hb=$(od -An -t d4 -j 12 -N 4 "$f" | tr -d ' ')
   tb=$(od -An -t d4 -j 52 -N 4 "$f" | tr -d ' ')
   head -c $((hb - tb)) "$f"
   tail -c +$((hb + 1)) "$f"
}

# The pictures (section 9 of a run): the same files, byte for byte.
# Prints the first difference, if any.
pics_same() {  # $1, $2 = folders of two runs
   a=$(cd "$1" && ls *.bmp 2>/dev/null | tr '\n' ' ')
   b=$(cd "$2" && ls *.bmp 2>/dev/null | tr '\n' ' ')
   [ "$a" = "$b" ] || { echo "different pictures: $a / $b"; return; }
   for f in $a; do
      cmp -s "$1/$f" "$2/$f" || { echo "$f differs"; return; }
   done
}
