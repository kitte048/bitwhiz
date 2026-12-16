# doc/manual

The bitwhiz manual: what the code computes and why, for anyone who finds
the repository. The plan, what owns what, and the milestones are in
`doc/design/manual.md` (approved Nov 8, 2026).

## Build

From the repository's top folder:

    make manual

writes `doc/manual/bitwhiz_manual.pdf` (pdflatex: the figures first, then
three passes), with `git describe` on every page. Needs a TeX distribution
with `tcolorbox`, `pgfplots`, `xurl` and `cleveref` (TeX Live and MacTeX have
them). The PDF is not kept in git; it is attached to each release
(`RELEASING.md`).

## Layout

| Path | What |
|---|---|
| `bitwhiz_manual.tex` | the preamble, the macros below, the cover's placement, the chapter list; its look (the cover, the contents, a page opening each chapter, headings in Helvetica, Purdue's golds) follows the ME 697 course summation documents |
| `chapters/ch*.tex`, `chapters/app*.tex` | one file per chapter and appendix; `references.tex` the bibliography |
| `figures/*.tex` | each figure's source (standalone TikZ/pgfplots), built to PDF by `make manual` |
| `figures/cover.tex` | the cover, a letter page; its curves are written and checked by `checks/cover.py` (run it with `--write` after a change to Material X or the closure) |
| `checks/*.py` | the manual's closed forms derived from their definitions (sympy, mpmath): `python3 doc/manual/checks/ch7_closure.py` prints `ok` per check |

## Writing here

- **Trace tags.** Under every equation the code computes, put
  `\trace{file}{routines}{tests}`: the source file under `src/`, the
  routines that compute it, the tests that check it (comma-separated; a
  test is a file under `tests/`, `test_x` meaning `tests/test_x.f95`).
  `tests/manual_check.py` (in `make test`, and first in `make manual`)
  fails if a routine or a test named in a tag is gone. It checks names, not
  equations: the equations are checked by `checks/` and by the tests.
- **Checked against.** A finished chapter opens with
  `\checkedagainst{version (commit)}{how}`. Change it when the chapter is
  checked against a newer commit.
- **Numbers.** A measured number goes with the commit it was measured at,
  or points to the study that measures it.
- **Not yet built.** A planned model or feature goes in its section with
  the `underdev` box at the top, and no trace tags (there is no code to
  point at). A chapter still to be written is a `\tocome{...}` box.
- **Scope.** A sentence that says what \bw\ does not do (no gases, no
  walls, no strength) carries a LaTeX comment starting `% SCOPE:` beside
  it, so it can be found and updated when the code changes:
  `grep -rn 'SCOPE:' doc/manual/`.
- **Owners.** The manual does not copy the deck reference
  (`input/README.md`) or the design notes' records; it points to them.
- **Style.** Student-facing and complete: full sentences, derivations where
  they help, American spelling, bitwhiz's units. Open literature only.
- **Symbols.** Defined once in the preamble where they recur (`\thv` for
  vartheta, `\Ps`, `\Pg`, ...) and listed in Appendix A.
- **Units on numbers.** A unit symbol goes on every number of a range, as
  NIST's SI guide asks: 10\% to 90\%, 0.5~km/s to 2~km/s, 135~K to
  438~K, never "10 to 90\%". A list may carry its unit once, at its end
  (3.3, 4.5 and 7.8~mm). Unit names are lower case (kelvin, pascal); only
  the symbols are capitalized.
- **Possessives.** Not on inanimate nouns where a compound or an "of"
  reads as well: "the shock state", "the free-surface velocity", "the speed
  of the front", not "the shock's state" (DK's review of 1.9.1).

## Review and freeze

The manual's text was read from start to end by DK at 1.9.1 (Dec 15,
2026), after each chapter's own read as it was written. From then on:

- **A reviewed chapter changes only by targeted edits:** a fix, a number the
  code changed, a new section for a new feature. Each such change is listed
  in Appendix C, with the release and what changed, so the review stays
  valid for every part that did not.
- **New material** (chapter 9, and any new chapter or section) meets the
  same standard before it joins: its derivations checked by a script in
  `checks/`, every computed equation trace-tagged, a read against the code,
  and DK's read.
- **The manual has its own version** (M2 when this review's edits are in),
  recorded in Appendix C beside the bitwhiz release it was checked against.
