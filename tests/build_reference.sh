#!/usr/bin/env bash
#**********************************************************************#
#  Build the parity tests' reference: the optimized executable of a    #
#  tagged release, from that tag's own files, in its own folder.       #
#  'make parity' runs this; by hand, from the bitwhiz folder:          #
#                                                                      #
#     ./tests/build_reference.sh v1.9.2                                #
#                                                                      #
#  It writes build/reference/<tag>/ (git ignores build/) and leaves    #
#  build/reference/<tag>/bin/bitwhiz_release. An executable already    #
#  there is kept: a tag's files never change, so neither does it.      #
#  The tag must be in this clone ('git fetch --tags' if not).          #
#**********************************************************************#
set -e
tag=${1:?usage: tests/build_reference.sh <tag>}
dest=build/reference/$tag
exe=$dest/bin/bitwhiz_release
if [ -x "$exe" ]; then
   echo "reference $tag: $exe (already built)"
   exit 0
fi
if ! git rev-parse -q --verify "refs/tags/$tag" > /dev/null; then
   echo "reference: no tag $tag in this clone (git fetch --tags)"; exit 1
fi
rm -rf "$dest"
mkdir -p "$dest"
git archive "$tag" | tar -x -f - -C "$dest"
# The tag's own Makefile, rules and flags. Its version line comes from
# a VERSION file (src/utils/make_build_info.sh), not from 'git
# describe', which here would read this clone's history: give it the tag.
printf '%s\n' "$tag" > "$dest/VERSION"
echo "reference $tag: building (a minute or two) ..."
( cd "$dest" && make ./bin/bitwhiz_release > build.log 2>&1 ) || {
   echo "reference $tag: the build failed (see $dest/build.log)"; exit 1; }
echo "reference $tag: $exe"
