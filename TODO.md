# TODO

Plans and open questions for bitwhiz. Items move out of this file when they
are done (the commit that does one says so). Release steps themselves are in
RELEASING.md (until Nov 5, 2026, the README's "Releases and nanoHUB").

Started Oct 23, 2026, the day bitwhiz 1.0.2 was approved for publication on
nanoHUB. Reordered Oct 31, 2026, after 1.0.3, from a brainstorm: one branch
again, the nanoHUB tool, gold-standard data, movies, HVRB, graded materials.
Reordered again Nov 2, 2026, after 1.1.0 (velocity profiles and the new
nanoHUB notebook, published) and the gold-standard data and its reader.
1.2.0 cut Nov 3, 2026: Mie-Grüneisen with temperature, the axis ends on
every picture, the shorter screen, `make runs`, movies in the class deck.
1.2.0 published on nanoHUB Nov 4, 2026 (with the notebook's MP4 movie),
and beta testing begun; the priorities reordered that day, from a roadmap
of next steps out to research. 1.3.0 cut Nov 4, 2026: HVRB (both methods,
verified against G2-G5) and its example deck. 1.3.1 to 1.3.3 Nov 5, 2026:
gfortran 8 debug builds, AV's energy conserved at a free surface, and a
partly burnt cell's solid held where it first pulls; the nanoHUB tool rebuilt
at 1.3.0 and working that day. Priorities rewritten Nov 19, 2026, after
1.9.0 (all six burn models released) and the post-release assessment
(`audits/v1.9.0_fable-5.2/`).

## Priorities
Rewritten Nov 19, 2026, from the v1.9.0 assessment's roadmap
(`audits/v1.9.0_fable-5.2/`, sections 3 and 4); items 4 to 10 and the
scope for gases and RF set Dec 14, 2026 (DK). The finished work that the
old list carried is recorded in the sections below.

Now, documentation (DK, Nov 19):
1. **The manual, from start to end,** about 10 pages at a time
   (`doc/design/manual.md`): the theory chapters drawn from the course
   (1D continuum mechanics in uniaxial strain, shock waves of finite
   thickness, the Riemann problem; the course's TikZ figures), the methods
   derived from them, step by step. (No appendix of Hugoniot data: the
   manual ships no library of fitted material constants, DK, Dec 15; the
   class decks' materials are examples.) Each chapter read
   against the code by an independent reviewer before DK's read. Then the
   frozen sheets leave `doc/` (M2), and manual 1.0 (M3) before JOSS.

Next, consolidation (with the manual's chapter 9, which describes them):
2. **`make verify`,** and a CI job running the verification scripts in
   their quick modes (finding G-05; section 8).
3. **Order of accuracy and the acoustic check as a test** (G-07; section
   8).

Then, results from the burn models (DK, Dec 14):
4. **A Pop-plot output file:** a standard for what every burn run reports
   (section 6). A design note first.
5. **Step 10, the calibration study:** each burn model fitted to HVRB's
   Material X for a single shock, then the double shocks (section 6),
   read from item 4's files; the SCCM 2027 abstract's content (section 9).
6. **nanoHUB:** the notebook's items as one release (section 2), its layout
   on nanoHUB first. (1.9.2 published Dec 16, 2026, with the manual in the
   tool.)
7. **Visibility and outreach,** once the manual is finished (section 9).

Then, the research platform:
8. **JWL products, subject to approval** (DK, Dec 14): a JWL products EOS
   and one open-literature explosive calibrated and compared with its Pop
   plot (sections 3 and 6) would take the open code toward real
   explosives, a line that may need approval once sponsors are involved.
   Not started without DK's approval.
9. **Distributions for model parameters,** with graded materials
   (section 7).
10. **The Pop-plot manifold study,** after item 4 (section 6).

Waiting for DK: F-13's remainder (`random.f95`, `timestamp.f95`),
StochasticIgnite's frozen seed (`audits/README.md`); and whether new work
goes through pull requests. (F-11 and F-14 accepted, F-15 fixed by a
comment, Nov 19.)

**Out of scope for good (DK, Nov 19): strength.** No deviatoric stress,
yield or plasticity will enter bitwhiz: it stays a hydrocode, well defined
and compact. `spall_strength`, a limit on the pressure in tension, is part
of the hydro and stays.

**Out of scope for the open code (DK, Dec 14, 2026): inert gas layers and
RF diagnostics.** bitwhiz will not model a gas as a material of the stack
(air or an atmosphere at ambient pressure, including a layer that vents),
nor a material's permittivity or an RF diagnostic: both would need
calibration to data that can not be published. Detonation products are not
affected: their EOS is part of a burn (`products = ideal_gas`) and stays;
a JWL products EOS is subject to approval (item 8). The two may be developed elsewhere, from the public
code under its Apache License 2.0; the open code stays focused on solids,
their burn models and their verification.

Throughout: no bloat. Cost per cycle stays the same or improves, and
`make test` stays a few minutes: 20 at the most (DK, Nov 12; at 1.6.0,
5 to 8 minutes on GitHub's runners, gcc 8, 13 and latest).

## 1. Velocity profiles (released in 1.1.0)
Design and status: `doc/design/distributions.md`.

- [ ] **Ramp decks that stay in compression,** as experiments are
      designed: realistic spall strengths, and a stack that never puts
      either layer in tension before `t_end` (a thicker window, an earlier
      `t_end`, a backing behind A). The four decks now turn spall off
      instead; `pulse_split_normal` cannot be fixed this way (its tension
      starts at t = 0).
- [ ] Verification: a linear compression ramp against the shock formation
      time from characteristics (derive it first, acoustic limit).
- [ ] Phase 2: sampling, `dist_inv_cdf`, and random velocity draws per cell
      (ensembles for uncertainty quantification).
- [ ] Later distributions: gamma, Weibull, log-normal.

## 2. nanoHUB tool (after 1.1.0)
These change the tool's notebook (`bitwhiz.ipynb` in the nanoHUB clone) and
the export; the Fortran is unchanged. 1.0.3 brought App Mode, the deck
picker, the Plot history button and the VERSION file. 1.1.0 brought every
release deck in the picker and the version in the banner (the export now
puts them in `examples/` and `bin/`: an installed tool's `src/` is
`drwxr-s---`), Upload a deck, Deck reference, captioned pictures (title,
run time, build; a file name under each), a run's old files cleared before
it runs, Files (a run, a kind, a file: Download, pictures as PNG; or the
run zipped), and plain messages for an empty deck, a bad title, a failed
run and an error inside a button (tests/test_notebook.py in the clone).
1.2.0 (published Nov 4) brought the pressure movie: after a run or a
redraw with frames, ffmpeg makes them one `<title>.mv_p.mp4`, played on
the page in an ipywidgets player, and the frames are removed (kept, and
listed under Pictures, if ffmpeg is missing or fails); a Movie kind in
Files; `<title>.resolved` under Deck; `steepening_hump` in the picker; a
run's old `.resolved`, frames and movie cleared before it runs (57 checks
in test_notebook.py). Notebook changes are best collected into one
release: each costs a push and an install.

- [ ] **More example decks** in the picker, each with a one-line label at
      the top of its comment box: a spall deck, AV against RS, later an
      HVRB deck (the U6 and velocity-profile decks are in, 1.1.0). And
      **wave overtake**: the class stack with a much thicker Ta backing and
      a thick Al target in place of Material X, so the reshock from the Ta
      overtakes the first shock in the Al: one stronger shock goes on, with
      a contact and a weak reflected rarefaction behind it (third order in
      shock strength: RS order 2 on a fine mesh, tracers through the Al).
- [ ] **Scripting example:** a cell showing that `bitwhiz` is on the path
      (`!bitwhiz my.deck`), and a short `%%bash` or Python sweep over
      `define u_fly` values.
- [x] **The manual in the notebook** (DK, Dec 14): a menu or button that
      opens the release's manual (`bitwhiz_manual_X.Y.Z.pdf`) beside the
      tool, so users can read it while they run decks. The export would put
      the PDF in `examples/` or `doc/`, readable by users. Under way for
      1.9.2 (Dec 16): shipped in the tool, the export's `MANUAL=` puts it in
      the clone's `doc/bitwhiz_manual.pdf` (DK chose the tool over a link
      to the GitHub release; the link stays as the notebook's fallback).
      Done in 1.9.2 (published Dec 16): the Manual button saves the tool's
      own copy, so `doc/` is readable on nanoHUB.
- [ ] **Layout on nanoHUB** (DK's test of 1.9.2, Dec 16, with screenshots):
      (a) **Deck reference** wraps the whole app in a second scrolling box:
      the classic notebook's auto-scroll (`.output_scroll`) takes over once
      the output grows past its threshold. Fix: a CSS rule in the notebook's
      own style, `.output_scroll {height: auto !important; box-shadow:
      none !important}`, so the output keeps its natural height (Deck
      reference's own 500 px panel still scrolls); test in the classic
      notebook, not only Voila (Voila has no auto-scroll). (b) In a narrow
      window the status line's run folder runs past the edge, clipped:
      let it break (`overflow-wrap: anywhere`). (c) Thin horizontal scroll
      bars under the outputs (the screen output, the pictures) were there
      before 1.9.2; 1.9.2 made the deck editor no wider than the page, so
      check what remains in the classic notebook. Resizing works: the
      buttons wrap and the pictures shrink with the window.
- [ ] **A Stop button:** a run holds the notebook's kernel until it ends,
      so a button cannot stop it. Run bitwhiz in a thread (or poll the
      process) so Stop can kill it; until then a long run must finish.
      The first of these for beta testers.
- [ ] **A movie frame to download** (asked Nov 4): the frames are gone
      once the MP4 is made. Choices: a "keep the frames" box by Run (they
      stay under Pictures); a time box under Files, Movie, that pulls one
      frame from the MP4 as a PNG (`ffmpeg -ss <t> -frames:v 1`; cheap,
      slightly softened by the compression); or a slider under the movie
      with Save (the most code; needs the frames). The time box fits
      best: a report wants one time. Wait for the testers.
- [ ] **The movie step's time:** the class deck felt slower end to end on
      nanoHUB than steepening_hump (3,432 cycles, 1,001 snapshots and 35
      frames against 2,023, 351 and 25; the encode itself well under a
      second here). Time the run, the encode and the page's movie apart,
      and say "movie made in X s" if the encode is the slow part.
- [ ] **Two sessions, one title:** two browser tabs running decks with the
      same title write the same folder. Rare; a lock file would catch it.
- [ ] **num_threads note** in the example decks' comments: 1 for class
      problems; 4 to 8 for large meshes on nanoHUB (24 shared processors, no
      CPU limit).
- [ ] **The mid-sample tracer** (`tracer = mid_x MatX@0.5` in the class
      deck) gives a scope view of limited use. Keep it, or trade it for
      gauges at the gold-standard positions (1, 2, ..., 9 mm into
      Material X, section 3), so the tracer plots compare directly with
      the reference data.

### Open questions (nanoHUB and Purdue)
- [x] **IP blocks:** support ticket #516409. The block followed git pushes
      (Oct 22 evening, Oct 23 morning) and also repeated page visits (Oct 23
      afternoon, no git). No block during the 1.1.0 release (Nov 1-2: one
      push of two commits and a tag, the install, one test session,
      approval). Resolved Nov 10: nanoHUB's server logged each push first
      as refused (Apache's AH01797) and then allowed it by another rule, and
      its fail2ban read the refusal as an attack and blocked the address;
      nanoHUB corrected the fail2ban configuration. One push per release,
      with its tag, stays the habit (RELEASING.md). The browsing case of
      Oct 23 was not addressed separately: watch for it with testers.
- [ ] **Copyright holder** on the license line (Apache 2.0, "custom" on
      nanoHUB): David E. Kittell, or the Purdue Research Foundation? Ask OTC.
- [x] **Export control:** a written determination from Purdue's export
      control office, now that the tool is public. KO, pyko and CAV_KO are
      precedents for public 1D teaching hydrocodes. Settled Nov 5: two
      Purdue faculty, familiar with the territory, approved in email that
      bitwhiz is open literature (DK has the emails, filed). The source is
      already public: the tool's wiki on nanoHUB has an "Inspect source
      code" button.
- [x] **GitHub's default branch is `main`**, at the year-old commit this
      clone's history starts from: a new clone lands there, not on
      `shock`. Done Nov 5: `main` fast-forwarded to `shock` (100 commits
      ahead, nothing to merge back), and `main` is the release line from
      then on (RELEASING.md; the export works by tag,
      so it needed no change but a comment).
- [x] **Tag v1.0.1** is in the nanoHUB clone but not here (v1.0, v1.0.2
      and v1.0.3 are in both). Find the commit it names and tag it here, or
      record why there is none. None (Nov 5): v1.0.1 is the clone's
      5fdf5c4 (Oct 23, 12:47, "Build with gfortran 9+"), source edited in
      the clone during the first install; no commit here has its `src/`
      (tree hashes compared, Oct 21-25). Its fixes came back in v1.0.2
      (10804e5, 13:32, whose `src/` is the clone's v1.0.2 exactly), and the
      one-way rule and the export script followed at 13:48. Never
      published: nanoHUB's versions of record are 1.0.2 (Oct 23), 1.0.3
      (Oct 26), 1.1.0 (Nov 2), 1.2.0 (Nov 4) and 1.3.0 (Nov 5). Recorded in
      RELEASING.md (Tags).
- [x] **The verification data may be public** (DK, Nov 5): the reference
      code's output is covered by its existing clearance for work with no
      defense or national-security application (as in DK's published
      papers that show it), and no part of that code's source is in
      bitwhiz, which was derived from the open literature and the
      equation sheets.
- [x] **The reference code stays unnamed** in `tests/verification/` and
      its READMEs (DK, Nov 5): to be conservative, for now.
- [x] **`image.bmp` stays in the history** (DK, Nov 5): a 1600x1600 test
      picture from the June 2026 colormap work (commit e60c05e, deleted
      from the tree Oct 6 in 513a16f), almost certainly DK's own photo of a
      model rocket. Removing it would rewrite every commit hash, and the
      docs cite hashes.
- [x] **Colormap credits:** Moreland, K. D., "Why We Use Bad Color Maps
      and What You Can Do About It", SAND2015-11068C, Sandia National
      Laboratories (2015), for the tables (his color-advice site), and the
      maps' originators where they are not his (viridis, plasma and inferno
      from matplotlib, Smith and van der Walt; Kindlmann et al.): checked
      against his page, in the README, with the colormap headers pointing
      there. Done Nov 5: the README's "Colormaps" (each map's origin and
      terms as his page gives them: cool-warm from ParaView, BSD; viridis,
      plasma and inferno from matplotlib, BSD-compatible; kindlmann from
      Kindlmann, Reinhard and Creem 2002; his own maps CC0), and a line in
      each colormap routine's and data module's header.
- [x] **Going public, for JOSS** (decided Nov 5; public Nov 5, 2026):
      JOSS asks for six months of public development (releases, issues,
      pull requests), counted from going public, or from six months of
      public availability with
      demonstrated use; the source has been on nanoHUB since Oct 23, 2026
      (1.0.2), so ask the editors which applies. Before the switch:
      `CITATION.cff`; `CONTRIBUTING.md` (issues, support, contributions);
      the README as a front page (what bitwhiz is, the nanoHUB link first,
      every dependency, Python 3 with NumPy and mpmath included; the
      release process moved to a maintainer's doc); CI running `make test`
      on every push; GitHub Releases from the tags. Then the switch, and
      new work through issues and pull requests. The copyright holder
      (above) is still open. Nov 5: `CITATION.cff` (valid, CFF 1.2.0, with
      DK's ORCID), `CONTRIBUTING.md`, and the README as a front page, its
      release process moved verbatim to `RELEASING.md`. CI: `.github/
      workflows/tests.yml` (`make test` and `make release` in the gcc:8
      and gcc:13 images, gcc:latest allowed to fail; the first run green
      on all three). GitHub Releases: v1.0.2 to v1.3.3, eight, notes from
      each version's commits with its tag and nanoHUB dates; v0.1, v0.9
      and v1.0 stay plain tags (named in v1.0.2's notes); all 11 tags on
      GitHub. Left: the switch. No copyright holder is named anywhere yet
      (LICENSE is the plain Apache 2.0 text), so the switch need not wait
      for OTC; a NOTICE file when it answers.

## 3. Verification: the gold-standard data
In the repository since Nov 2, 2026, byte for byte with `SHA256SUMS`, and left
out of the nanoHUB export: `tests/verification/inert_gauges/` (G1, inert) and
`tests/verification/hvrb/` (G2-G5), each with a README (provenance, tracers,
format, trust windows, suggested tolerances). From DK's independent Eulerian
code, Oct 30, 2026; the originals and the derived results are in the course
folder's `Equation_Sheets/HVRB_rev-0/verification/`. The format is that of
`tests/verification/`, with more per tracer: DENS, TK (temperature), XRN3
(reaction progress, lambda); MJKG is written but empty. (Thinning the rows was
tried and dropped: the reactive files keep 94-100 % of their rows, and git
stores the twenty files compressed, about 7 MB.)

The reader, `tests/verification/gold.py` (Python 3, NumPy), reads every file
in `tests/verification/` (the five `ME697_*.dat` too) and computes the
derived quantities with the dataset README's definitions: arrival, shock
speed fit, run distance, first-shock state, trust window, energy drift, and
the exact impedance match. `python3 tests/verification/gold.py` reproduces
that README's published tables (76 checks, Nov 2, 2026). (That README's G5
energy drift at 100 zones/mm read 0.004 %, 0.00346 rounded twice; corrected
to 0.0035 % there, Nov 2.)

bitwhiz against G1 (Nov 2, 2026): `inert_gauges/g1_inert.deck`, run and
checked by `tests/verification/compare_g1.py` at the five velocities, AV, 100
zones/mm: 25 checks, all pass. The first shock at 1 mm (P, u, rho) within
0.001 % of the exact impedance match; arrivals within 5 ns; energy drift
0.0011-0.0017 %, half the reference's (0.00000 % since 1.3.2: AV's
free-surface fix, section 8). Results in `inert_gauges/README.md`.

- [ ] **The arrival offset:** bitwhiz's arrivals are 0 to 4.4 ns later than
      the reference's at every gauge and velocity, never earlier (within
      the 5 ns tolerance and the output spacing). Likely how each code
      spreads the shock's foot, which the 0.05 km/s threshold reads. Rerun
      with RS order 2 and at 200 zones/mm: does the offset follow the
      method, the mesh, or neither? Nov 5: very likely the reference's
      own 5 ns rows. With bitwhiz's rows at 0.5 ns, its G3 arrivals (RS
      order 2) run 0 to +5.5 ns from the reference's, never earlier
      (`compare_hvrb.py`'s tolerance is now 7.5 ns for it). G1 rerun with
      `tracer_dt = 0.0005` would settle it for AV.
- [x] **Temperature at the G1 gauges** (Nov 3, with MG+T, section 5):
      `compare_g1.py`, 40 checks, all pass. bitwhiz's TK is the formula's
      at its own state to 1e-11 K, and within 0.03 K of the exact
      Hugoniot temperature at 1 mm; the formula at the reference's own
      state agrees with its TK for PMMA to 0.004 K. Material X: the
      reference is 0.9-4.6 K hotter (growing with the shock, the same at
      every depth, and after the Ta reshock too: 788 K vs 784 K).
- [x] **How the reference's EOS tool computes T and e_c** (Nov 3): one
      query of the tool (`inert_gauges/eos_tool/`). Its pressure is
      bitwhiz's; its Material X cold energy is not the integral of that
      pressure (PMMA's is), which is G1's 0.9-4.6 K, to 0.006 K; its
      pressure's zero at 298.0014 K is G1's start. Not pursued further:
      bitwhiz has its own temperature standard (T1-T5,
      `doc/design/materials.md`), and G1's TK is reported, not checked.
- [x] **G2-G5 (reactive), with HVRB** (Nov 4): `hvrb/g2_react.deck` (class
      stack) and `hvrb/g3_poplt.deck` (thick flyer), compared with
      `hvrb/README.md`'s tolerances by `compare_hvrb.py`: 36 checks, all
      pass (`doc/design/materials.md`, phase 3, step 5, the table).
- [x] **G2-G5 with RS order 2** (Nov 5): `compare_hvrb.py --rs`, 31
      checks, all pass with the arrival tolerance at 7.5 ns, one reference
      row and half again (the script's docstring says why; G3 reached +5.0
      and +5.1 ns against 5). G4's D within 0.08 % of D_CJ; energy to
      round-off.
- [ ] **The 25 zones/mm difference:** bitwhiz AV's PDV arrival is 13 ns
      early at 25 zones/mm against the reference's 25 zones/mm run (RS
      order 2 about 7; from 50 zones/mm up within 1 ns), where the reaction
      zone spans 3 to 4 cells. Which part of the scheme (AV's q in the
      reaction zone, the burn's first-order quadrature of Phi over a long
      dt, the closure's sound speed) sets it, and does a burn time-step
      limit (Delta lam per step) close it?
- [x] **The AV spike in the HVRB class deck** (DK, Nov 5): with AV, the
      pressure behind the detonation has a spike, then a thin valley,
      before the Taylor release wave; RS order 1 and order 2 do not, and
      their profiles look better (the AV behavior recalls the commercial
      code's, at times). The spike starts out attached to the release
      wave, and the valley opens later (DK). Looked at Nov 5 (35
      zones/mm, AV against RS2): from 0.85 us a plateau near 21 GPa,
      below P_CJ = 25, opens 3 cells behind AV's spike and widens (about
      8 cells by 1.45 us); lam reaches 1 within 2-3 cells, inside AV's
      smeared shock. AV's front runs at 7.68 km/s over 0.8-1.5 us, RS2's
      at 7.56, and the weak branch at 7.68 km/s (the Rayleigh line on the
      products' Hugoniot) is about 20.5 GPa. So AV looks to be on a weak
      detonation once the overdrive decays, RS2 on the strong branch;
      perhaps the same as AV's G4 D 0.2-0.3 % above D_CJ (RS 0.0 %) and
      G5's 13 ns at 25 zones/mm. One mesh, one fit, the front still
      decaying: suggestive, not proof.
      Caution (DK): a burn adding energy during the viscous work at the
      shock front is not unusual, and the production code shows similar
      behavior. This is what AV does with this burn, imperfect as it may
      be, not a feature to remove; and any burn control (a threshold on
      the AV pressure, a shock counter) would be a deck key, documented
      and verified like any other. So none without strong cause.
      Next: characterize, not fix. AV's front speed, the plateau and its
      width against mesh (G4, 25 to 400 zones/mm, and the class deck).
      Acceptable if they converge (D to D_CJ, the plateau gone) as the
      mesh refines; then a resolution guide in the docs (cells per
      reaction zone) and, for the class, AV against RS on this deck.
      Done Nov 5 (`tests/verification/study_av.py`, set A;
      `doc/design/av_study.md`): it converges. G4's D is 3.0 % fast at 25
      zones/mm, 0.38 at 50, 0.21 at 100, 0.03 at 200 and 0.02 at 400 (RS2
      0.00-0.02 at every mesh); the plateau is gone from 200 (28 cells
      across the reaction zone, 0.14 mm). The guide is in
      `input/README.md` (Material block) and the class deck's notes.
- [x] Check that the data's HVRB inputs match the equation sheet bitwhiz
      will follow (Nov 4): the dataset's README cites `HVRB_Eqns_v3.tex`;
      the sheet's model and constants are the same in v3 and v8, frozen
      as `doc/HVRB_Eqns_v8` (`doc/README.md`).

## 4. Movies: profiles along x
Done Nov 2-3, 2026: `movie_frames = N` (Output block; 0 or absent = none; 2
to 50, so no deck can flood its folder) draws a pressure movie from the
history file: P against x, one frame from the snapshot nearest each of N
times spread evenly from 0 to the last snapshot (a subset of the snapshot
times; plots_only redraws it). Files `<title>.mv_p_<cycle>.bmp`, the cycle
in six digits; frames titled PRESSURE AT TIME = +1.234 US (new glyphs in the
stroke font); axes fixed for the whole movie (x as the t-x diagrams', y by
the plot_range rule). About 0.08 s a frame in the release build. Drawn by
draw_profile, now under draw_trace too (tracer plots unchanged, byte for
byte). input/README.md, section 9b; the class deck's key reference; deck
tests and a history-file test (the frames worked out again in awk;
plots_only byte for byte). The first version (Nov 2: `movie_dt`, three
movies, P, u and density) gave no bound on the number of pictures; a
small movie_dt made hundreds. A movie is a preview: figures come from the
history file.

- [x] **The nanoHUB notebook** (1.2.0, published Nov 4): the frames made
      one MP4 with ffmpeg and played on the page, then removed; a Movie
      kind in Files (section 2).
- [ ] **Velocity or density movies,** if wanted later: re-engineer them
      then (velocity at the faces; density as R0 dx0/dx, the history file
      has none; for density, rho/rho0 or eta reads better across materials
      as different as Ta and PMMA). Removed Nov 3 to keep the code small.

## 5. Material models: the architecture
Design note `doc/design/materials.md`, approved Nov 3, 2026: one equation of
state per material, `eos = mie_gruneisen` (the default: read and computed
exactly as now, every existing deck bit for bit) or `eos =
mie_gruneisen_t` (the same P and c, plus temperature: `CV`, `T0`); add-ons
later in the same pattern (`burn = hvrb`). The model is chosen once per
layer, never per cell per cycle. Extra state (here e_c and T) lives in
the model's own module (`src/modules/temp_mod.f95`, arrays by cell, the
database untouched), allocated only when a deck uses the model, and goes
to the tracer and history files when present. Each cell carries its own
cold energy e_c ("plan C"), so constants graded cell by cell (section 7)
need no tables.

- [x] **Phase 2: Mie-Grüneisen with temperature** (Nov 3): keys, the
      temperature module, the per-step update, `TK` in the tracer and
      history files, T range and hottest cell (intact cells) in the log,
      the six tests;
      every old deck bit for bit; G1's temperatures checked
      (`compare_g1.py`, 40 checks). Notes on the build in the design note.
- [x] **Release 1.2.0** (Nov 3; on nanoHUB Nov 4): MG+T and its
      verification (T1-T5);
      the axis ends on every picture; bitmaps a row at a time; the
      screen (132 lines, `<title>.resolved`, section 8's file sizes);
      `make runs`; pressure movies in the class deck,
      `pulse_split_normal` and the new `steepening_hump`. Tagged on
      `shock`; the nanoHUB tool with it, with the notebook's MP4 movie,
      the `.resolved` download and `steepening_hump` in the picker
      (section 2), approved and published Nov 4; beta testing begun.
- [x] **Release 1.3.0** (Nov 4): HVRB with ideal-gas products (both
      methods, verified against G2-G5), `XRN` outputs, the example deck
      `me697_hvrb_2p00.deck` in the nanoHUB picker. Tagged on `shock`, the
      nanoHUB tool with it; then test and approve. Rebuilt on nanoHUB and
      working, Nov 5.
- [ ] **A broken cell's temperature:** written as computed, it falls as
      the cell opens (P floored at 0, e_c following V): -4,693 K in G1's
      spalled PMMA at 2.00 km/s. The log skips broken cells. Decide what
      a broken cell should carry (freeze e_c at the break? report 0?)
      with HVRB or a damage model. A burning cell's, done Nov 5 (1.3.3):
      its solid held where it first pulls, its e_c frozen there
      (`doc/design/materials.md`, phase 3); T stays above 0 with RS, and
      with AV but for one free-surface end cell (section 8). The same
      hold may suit an inert broken cell: e_c frozen at the break.
- [ ] **Constants per cell** for grading (section 7): the database's
      layout for them, when grading starts.
- [ ] **An EOS stop in a stack of foils** (found Dec 22, 2026, at v2 stage
      4b; v1.9.2 stops the same way, at the same cell and cycle). A 2 mm Al
      flyer at 1.0 km/s into 24 foils of 0.15 mm, copper and PMMA in turn, 12
      cells each, then 6 mm of PMMA; method RS, order 2, CFL 0.6, spall
      strength 5 GPa everywhere. At 1.548 us a PMMA cell (foil_17) stops the
      run: "compressed past the reach of the Hugoniot (Us > 100*C0)". At 0.3
      km/s it finishes. Find out whether it is the problem (PMMA held in
      5 GPa of tension, then recompressed) or the method: a realistic spall
      strength, method AV, order 1 and a finer mesh.

## 6. Material models: new ones
Each one checked against the commercial reference code on a small set of
decks.

- [x] **Mie-Grüneisen with temperature** (Nov 3): section 5, phase 2,
      and `doc/design/materials.md`. HVRB needs it: its closure puts
      reactant and products at one density and one temperature.
- [x] **Strength:** out of scope for good (DK, Nov 19): bitwhiz stays a
      hydrocode (Priorities).
- [ ] **Spall: is the knocking physical?** With spall on, the profile
      decks break the aluminum in many cells, and the broken pieces knock
      against each other: a sawtooth in the tracer velocities (period about
      0.07 us at 25 zones/mm). Find whether it is physical (scabs
      colliding) or numerical (broken cells reopening and closing): mesh
      and method dependence, and a comparison with a damage model.
- [x] **History-variable reactive burn (HVRB)**, following the equation
      sheet (`Equation_Sheets/HVRB_rev-0/HVRB_Eqns_v8.tex`, published as
      `Class_Project/HVRB_Eqns_rev-0.pdf`; frozen as `doc/HVRB_Eqns_v8`,
      Nov 4, 2026): reactant Mie-Grüneisen with the energy shift
      Q, ideal-gas products, density-temperature equilibrium, the HVRB rate
      (P_R, Z_R, M_R, X_R, P_I, tau_0). Checked against G2-G5 (section 3):
      run distance, the Pop plot, D_CJ = 7.500 km/s within 0.5 %, the mesh
      study. Then with a JWL products EOS (subject to approval; Priorities,
      item 8). Design: `doc/design/materials.md`,
      phase 3 (approved Nov 4). Step 2 done Nov 4: modules `hvrb` and
      `products` and `test_hvrb` (11 checks, 50 digits). Step 3a done Nov
      4: the deck keys, module `burn`, method AV, `XRN` in the tracer and
      history files, the inert limit bit for bit; G2 at 2.00 km/s already
      within 5 ns at every gauge. Steps 3b and 4 done Nov 4: method RS,
      with the reaction's source in its order-2 predictor (per cell, per
      step); AV, RS order 2 and order 1 all within 5 ns of G2 at every
      gauge at 2.00 km/s, and AV and RS order 2 at 1.50. Step 5 done Nov
      4: G2-G5 all pass (section 3); the example deck
      `input/me697_hvrb_2p00.deck`, exported to nanoHUB with the others
      (decided Nov 4: the model in action, for students who do not use
      Fortran). Released in 1.3.0.
- [x] **Phase 4: five more burn models** (DK, Nov 6; design
      `doc/design/burn_models.md`, approved Nov 6): six in all, each
      with ideal-gas products and the common C_V. FlashFire,
      StochasticIgnite and ThermalCascade, proposed by ChatGPT 4o-mini in
      D. E. Kittell et al., "A Short Survey of Current Reactive Burn Model
      Capabilities as of Mid-Year 2025", SAND2025-09228, Sandia National
      Laboratories (July 2025), doi:10.2172/2585504, repaired where they
      cannot run as written, with SURF's lead-shock detector for their
      shock pressure (Menikoff and Shaw 2010); HALO (Hot-spot Activation,
      Loss and Overlap), DK's 2016 ADRB model revised; and CLAUDE (Centers
      Lit by Accumulated Unrecoverable Dissipated Energy), proposed by
      Claude at DK's invitation, on the list as described. Steps: the
      closure factored out (HVRB bit for bit; step 2, done Nov 6), the
      per-cell layout and the deck keys from one table (step 3, done Nov
      6), the detector (step 4, done Nov 6; a smooth ramp's foot is
      marked, P_s -> 0 with the mesh: accepted, DK, Nov 7), then one model
      per release (ThermalCascade, step 5, done Nov 7; FlashFire, step
      6, Nov 12; StochasticIgnite, step 7, Nov 12; HALO, step 8, Nov 13;
      CLAUDE, step 9, Nov 14), CLAUDE last;
      then the study (each model tailored to Material X's HVRB for a
      single shock, then double shocks). Sources
      in the course folder's `Class_Project/Literature/Burn_Models/`.
      All six released, 1.3.0 to 1.9.0 (Nov 4-16); the study is step 10
      (Priorities).
- [ ] **A Pop-plot output file** (DK, Dec 14): every run with a burn writes
      a small, standard file for harvesting, one row per burning material:
      its input (first-shock) pressure, and the run distance and run time
      to detonation, as absolute values measured from the material's
      entering face (left or right). The transition must be picked by a
      robust rule, not a raw threshold: candidates are an offset
      construction (as the 0.2 % offset on a stress-strain curve) or the
      point of greatest curvature (acceleration) of the front's x-t path.
      Also: several burning materials in one stack, a run that does not
      detonate, and agreement with the verification studies' hand-picked
      run distances. A design note first (`doc/design/`).
- [ ] **The Pop-plot manifold study** (DK, Dec 14; after the Pop-plot
      file): use bitwhiz's throughput to map the sets of each model's
      parameters (objects in R^N) whose Pop plots lie near a given straight
      line in log-log space, over pressures above the ignition threshold
      and short of prompt detonation.

## 7. Graded materials (research)
After phase 4, the burn models (DK, Nov 6).

- [ ] **Constants graded through a layer** by a profile, as `xvel_profile`
      grades velocity, with the `distributions` module (so after the merge,
      section 1): for example Gamma_0, or P_R in an HVRB material. Deck keys
      parallel to the velocity profile's.
- [ ] **Distributions for every model parameter** (DK, Dec 14): any
      material or burn constant given as a distribution (the `distributions`
      module's), sampled per cell or per bin of initial position, as
      StochasticIgnite's noise is, so that ensembles show a model's spread;
      with the graded profiles above, one deck syntax for both.
- [ ] **Physics before code:** which constants can vary on their own and
      which must move together (rho_0 with c_0, s_1; the product
      Gamma rho = Gamma_0 rho_0), and the state each cell starts in.
- [ ] **Verification:** a step in a constant reproduces a two-layer stack;
      a smooth gradient converges with the mesh; a literature search on
      shocks in graded (functionally graded) materials for comparison
      cases.
- [ ] **The t = 0 mesh and parameters, in a file of their own** (DK,
      Nov 4): once constants vary cell by cell, the deck no longer shows
      what each cell got. Written once at setup, beside the other outputs:
      every cell's position (its faces, or center and width), layer and
      material, its state (rho, e, u, P, T) and every constant it carries
      (R0, C0, S1, S2, G0, spall_strength; CV, T0; the burn's PR, ZR, MR,
      XR, PI, TAU0; the products' GAMMA, Q; 0 where a cell's model has
      none), with names and units in a header, so a short Python script
      can plot, say, the initial density, T0, G0 and PR against x. Plain
      CSV, one row per cell (as the tracer file), or the history file's
      binary layout if meshes get large; decide with the graded deck keys.
      Its reader, and a check that it matches the deck (the setup audit's
      numbers), in the tests.
- [ ] The goal: take bitwhiz from a teaching tool into current research on
      shocks in graded materials, and publish there.

## 8. Development and performance
- [ ] **Performance budget:** time a fixed set of decks (cycles per second,
      1 and 4 threads) before and after each material-model change, and
      keep the numbers in the commit message. A change that slows the
      default Mie-Grüneisen path needs a reason.
- [x] **Bitmaps written a row at a time** (Nov 3): `bmpmaker` packed
      each row and its padding, one write per row instead of per pixel.
      Every bitmap byte for byte the same (103 pictures, debug and
      release); the class run 1.5-1.8 s to 1.17 s, `plots_only` 1.40 s
      to 1.06 s (release, 2-core Linux).
- [ ] **Pictures still cost more than the physics:** the class run's
      time loop is 0.29 s of its 1.17 s. The colormaps search the table
      by bisection for every subsample of every pixel (`cmap_viridis`,
      38 % of the profile, then `draw_tx`, 22 %); a table lookup would be
      faster but may move a color by one level, so the picture tests'
      expected values would change on purpose.
- [x] **The screen, for an impatient reader** (Nov 3): 250 lines down
      to 132 for the class deck. The resolved deck goes to
      `<title>.resolved` (not `.deck`, so `input/*.deck`, the tests and
      the nanoHUB picker never take it for a deck; `plots_only` keeps
      the run's), and section 2 names it; deck errors print under
      section 2's heading; one rule between sections; section 8 lists
      the files written with their sizes (the history file's frames
      too); times and wall time per cycle as plain numbers; the command
      line is read before the banner, so a usage error prints alone.
      Every heartbeat, tracer row, history frame and picture the same.
- [x] **nanoHUB, with 1.2.0** (published Nov 4): `<title>.resolved`
      among the notebook's downloads (Files, Deck), the run log read
      there at about 130 lines, and `steepening_hump.deck` in the picker
      with its movie.
- [x] **nanoHUB: the movie as a movie** (1.2.0, published Nov 4): after
      a run or redraw with `<title>.mv_p_*.bmp`, the notebook encodes
      them with ffmpeg (nanoHUB's has libx264: `-framerate 7
      -pattern_type glob -c:v libx264 -pix_fmt yuv420p -crf 20`,
      input/README.md section 9b), shows `<title>.mv_p.mp4` on the page
      in an ipywidgets player (`ipywidgets.Video`; a `<video>` tag on
      older ipywidgets), lists the .mp4 under Files (Movie) and not the
      frames, and deletes them once the movie is written (kept if the
      encode fails). steepening_hump's 25 frames, 35 MB of bitmaps, make
      a 66 KB movie; the class deck's 35, about 100 KB.
- [ ] **The temperature's cost** (found Nov 4): carrying T (`eos =
      mie_gruneisen_t`) makes a cycle about 6 times as long (G1's deck,
      2,700 cells, release: 1,203 against 207 us). Per cell per cycle,
      three Pi evaluations and three exponentials (the Gauss points), one
      more for T, and a burning cell does it twice (its cold step before
      the pressure, then temp_update's of zero length). Profile first;
      then, e.g., the growth factors from one exponential, the zero-length
      step skipped, a burnt-out cell's (lam = 1) cold curve not carried at
      all (nothing uses it). Bit for bit where possible; where not, the
      test values stay within T1-T5.
- [ ] **History file size:** 12.3 MB for the class deck, 123 MB at 10
      times its resolution (plot_dt = 0.005 us, 1001 frames). Section 8
      now reports it at the end (Nov 3); still to do: say it at the
      start, or warn above some size, before a student fills a nanoHUB
      quota.
- [x] **`make runs`** (Nov 3): every deck in `input/` (release build)
      into `runs/<deck>/` with its screen and files, one line per deck;
      `make tidy` removes `runs/`. About 10 s, 240 MB for ten decks.
- [ ] **Test-time budget:** `make test` stays a few minutes (about 4.5
      on 2 cores, Nov 3; 2.8 after the deck tests' change below; over 10
      would be too long). A new model
      brings unit tests and one or two short decks, not long runs.
- [ ] **Measure the order of accuracy:** a refinement study on a smooth
      problem (a small-amplitude sine wave, or a gentle ramp before the
      shock forms) at 4 or 5 resolutions, AV and RS order 1 and 2. Expect an
      L1 slope near 2 for RS order 2 and near 1 for order 1; L-infinity
      lower for order 2, where Van Leer clips the slopes at extrema. Keep it
      as a test, and use it with the ramp verification for 1.1.0.
- [ ] **The impact plane: Noh wall heating, or more.** W. F. Noh, "Errors
      for calculations of strong shocks using an artificial viscosity and
      an artificial heat flux," J. Comput. Phys. 72, 78-120 (1987): where
      an AV shock forms (a wall, an impact plane) the first cells take too
      much entropy as it starts, and in a Lagrangian code without heat
      conduction they keep it: T (and a density dip) wrong for the rest of
      the run, P right (W. J. Rider revisited it, J. Comput. Phys., 2000).
      TK shows it in G1 at 2.00 km/s, t = 1.0 us, against plateaus of 383 K
      (Al) and 736 K (Material X): the Al cells next to the impact plane
      +25 to +47 K (wall heating), but the last Al cell -19 K and the first
      Material X cell -173 K, which pure wall heating does not do (the
      momentum-weighted impact face splitting the first step's energy?).
      The `impact` tracer reports that last Al cell. Study: mesh (does it
      stay a few cells wide?), AV against RS, BL and BQ, and Noh's
      artificial heat flux as a possible cure.
- [x] **AV energy at a free surface:** with AV, the energy error jumps
      when a shock reaches a free surface (ramp_linear: -6.8e-4 at 25
      zones/mm, first order, -4.3e-5 at 400), and is flat otherwise; RS
      conserves energy to round-off. Find which term does it (the
      free-surface face, q in the last cell) and whether it can be made
      conservative. Done Nov 5 (1.3.2): the energy update's end-face
      stress averaged the end cell's q with the void's, half of q as work
      by the void (-9.6e-3 with a burn at the surface). With none, AV
      conserves total energy to round-off on every deck, as RS does.
- [x] **AV at a free surface, what is left:** (a) the peak: on the ramp
      decks AV's free-surface velocity peaks about 9 % above RS order 2's
      (ramp_linear: 2.28 against 2.09 km/s; 0.4 % more since 1.3.2 kept
      the energy the end face leaked). The end node has half a cell's
      mass and takes the end cell's full q. (b) The end cell's
      temperature: Material X struck at 1.00 km/s (AV), the free-surface
      cell, barely burnt and blown off to 1/500 of its density, reaches
      -968 K, its e falling 1.39 kJ/g with no -P dv of its own: AV's
      update takes the growth of the cell-centered (1/2) ubar^2 from e.
      One study with the class deck's spike (section 3): mesh, BL and BQ,
      against RS. Done Nov 5 (`study_av.py`, sets B and C;
      `doc/design/av_study.md`): (a) against an exact square shock, AV's
      free surface overshoots by 6 % on every mesh for about 2.5 cells'
      transit, its integral first order and its plateau exact (RS2 0.37 %
      the same way); the ramp's two peaks are this transient. (b) The end
      cell, near -1000 K on every mesh (25 to 400 zones/mm), one cell of
      vanishing mass; a compatible energy update would remove it, but
      changes the class sheet's scheme. Both documented
      (`input/README.md`, Solver); no code change. BL and BQ not varied.
- [ ] **Acoustic verification as a test:** the four profile decks at 1e-4
      of their amplitude against exact linear acoustics (invariants
      p +/- Z u, impedance matching at the contact, p = 0 at the free
      surfaces) matched in L1 to 0.01-0.5 % with AV and RS2 at 200
      zones/mm (Nov 1, 2026). Keep it as a test; it also measures the
      order of accuracy on smooth parts of the solution.
- [ ] **Faster deck tests:** every clean deck ran three times (the run and
      the resolved-deck round trip); since Nov 3 twice, the round trip
      using the `<title>.resolved` the first run wrote (deck tests 160 s
      to 105 s on 2 cores), each in its own scratch folder. The second run
      could be a reading check without a full run: about 30 s more.
- [x] **gfortran 8 debug builds** (Nov 5, 1.3.1; nanoHUB has 8.3):
      `ieee_value` raised the invalid flag there, which the debug build
      traps; the NaN constants are now bit patterns in `bit_mod`. Release
      builds were never affected; gfortran 8.4 and 13 give the same bits
      on every deck.

**From the v1.4.0 review** (Claude Fable 5.1, Nov 7-8, 2026;
`audits/v1.4.0_fable-5.1/`, with the finding tracker in
`audits/README.md`). Its documentation findings F-01, F-03 and F-08 were
answered in 1.4.1's docs; F-02 goes to the manual. The rest, for 1.5.0 or
later:
- [ ] **F-04, ThermalCascade's run distance against mesh:** 3.30, 3.10,
      3.05, 3.00 mm (AV) at 25 to 200 zones/mm, still moving; run
      `study_tcas.py`'s E2 to 400 zones/mm and report the converged value.
      The rate is held at the step's start (T^n, P_s), first order in dt:
      say so in the manual; a predictor (midpoint) temperature, maybe,
      later.
- [ ] **F-05, lam never 1 in ThermalCascade:** its exact step only
      approaches 1, so the run log's "Cells burnt out" (`maincode.f95`,
      `count(lam >= one)`) reads about 0 (1 of 350 in the example, by
      rounding). Count burn-out the same way for every model (lam >= 1 -
      1e-12, or report the cells above 0.999); the screen changes, the
      results do not. (a) done in 1.6.1: lam >= 1 - 1e-12. Open, (b): with lam < 1 the solid's EOS is always
      evaluated, so a reactant with S2 >= 0 compressed past its Hugoniot's
      reach would stop the run where HVRB would not; a cutoff in 1 - lam,
      made on evidence, when such a reactant burns (`materials.md`).
- [ ] **F-06, implicit interfaces:** 23 calls to external procedures
      (`bmpmaker`, `cmap_*`, `apply_colormap`, `r8_uniform_01`) that the
      compiler can not check, the warning silenced in the `Makefile`; give
      them explicit interfaces (a module, or interface blocks).
- [ ] **F-07, history for reviewers and golden hashes:** give a future
      review the full history (the v1.4.0 review had a one-commit copy, so
      "bit for bit against the commit before" could not be rechecked from
      it), and add golden-output hashes for a few HVRB and ThermalCascade
      decks to `make test`, so bit for bit is checked, not only claimed.
      The hashes are left outstanding (DK, Nov 12): bits are guaranteed
      debug against release on one machine, not across platforms' math
      libraries (a Mac and GitHub's Linux runners may round exp and pow
      differently), so pinned outputs could chase a ghost. Not a
      priority; the full history for reviewers still stands.
- [x] **F-09, a shadowed name:** `heartbeat_line` and `finish_tracers`
      (`maincode.f95`) declare a local `tk` (clock ticks) that hides the
      temperature array `tk`; rename it (`ticks`). No effect on results. Done in 1.6.1: `ticks`.
- [x] **F-10 with F-03, deck checks:** `G0` and `S1` take any real; check
      S1 > 0 (or warn), and stop or warn on `XR` above 25, where
      `hvrb_lambda`'s series loses digits (`input/README.md`). Done in
      1.6.1: S1 > 0, G0 >= 0, XR <= 25 (`bkey_max`).

## 9. Publication: JOSS and SCCM 2027
- [x] **Public on GitHub, Nov 5, 2026.** JOSS's six months of public
      history run to May 5, 2027. (Nov 6: JOSS's guides make it a hard
      gate on the repository itself, public for more than six months with
      activity spread across them, and check how the commits are
      distributed; nanoHUB's availability since Oct 23 almost certainly
      does not count. Submit after May 5, 2027.)
- [x] **Zenodo,** checked with the first release after going public
      (v1.3.4: the docs and CI since v1.3.3, exported to nanoHUB too).
      Then the DOI badge in the README and the concept DOI (the one for
      every version) in `CITATION.cff`. Done Nov 6: v1.3.4 archived as
      doi:10.5281/zenodo.23999298; the concept DOI, for all versions,
      doi:10.5281/zenodo.23999297, in the README (badge, Citing) and
      `CITATION.cff`.
- [ ] **The scope question:** is a course's reference hydrocode with
      research use (HVRB, graded materials) in JOSS's 2026 scope? JOSS has
      no pre-submission channel (Nov 6: neither its submission nor its
      editorial guide describes one); scope is judged after submission, in
      the public pre-review issue. So: submit in May and let pre-review
      answer, or write to an editor informally (DK; an outline from Nov 6:
      what bitwhiz is, research use first, design and verification, AI
      assistance, the question, the timeline).
- [ ] **Keep the activity spread to May:** JOSS checks the commits'
      distribution, and 100 of them fell in Oct-Nov 2026. Steady work
      through issues, pull requests and releases (above) is the answer.
- [ ] **The public trail through spring:** TODO items opened as issues,
      work merged through pull requests, and releases at a steady pace
      (each to nanoHUB). JOSS looks for sustained development, and this is
      the work anyway.
- [ ] **Evidence of use,** collected as it happens: nanoHUB's usage
      figures, course use (ME 697, Fall 2026), any outside users or issues.
      Dec 14, 2026: 32 nanoHUB users and 166 simulation runs; an AI web
      search finds the tool's page.
- [ ] **Visibility and outreach** (DK, Dec 14; after the manual is
      finished): a short page on what is new in bitwhiz, around the theme
      of open burn models and reactive-flow teaching for everyone; the
      planetary-impacts and astrophysics community (impacts.wiki), and a
      first contact there; where else a verified, browser-run hydrocode
      would be noticed.
- [ ] **The JOSS paper:** `paper.md` and `paper.bib`. Summary; statement of
      need (an open, verified 1D hydrocode for teaching and reactive-burn
      research, in a browser; against KO, pyko and CAV_KO, section 2); the
      design (frozen equation sheets, verification against 50-digit
      references, exact answers and independent data, the AV
      characterization); research impact; and the required AI-usage
      section, from the README's Acknowledgements. JOSS requires that
      section to give the tools or models with versions, where they were
      used (code, documentation, the paper), the nature and scope of the
      help, and confirmation that people reviewed and validated the
      results and made the core design decisions; an incomplete one can be
      treated as an ethical breach. A draft by about March 2027, submitted
      after May 5.
- [ ] **SCCM 2027,** the 25th Biennial Conference of the APS Topical Group
      on Compression of Condensed Matter: June 20-25, 2027, Sheraton
      Grand Chicago Riverwalk (the GCCM meeting page, Nov 17; an earlier,
      tentative announcement of a joint AIRAPT-SCCM meeting gave June
      28-July 2). An abstract on bitwhiz (the course's verified
      hydrocode, HVRB reimagined, what AV does at a detonation and a free
      surface, and phase 4's six burn models on the same problems, single
      and double shocks); the abstract deadline is not posted yet, so watch
      the APS
      page; a proceedings paper if the meeting offers them. The JOSS paper
      could be in review or accepted by the talk.

## Ideas (further out)
- **Values and units on every plot:** the axes' ends (xmin, xmax, ymin,
  ymax) written on the t-x diagrams, tracer plots and movie frames, the
  bitmaps kept at their size and the plot area shrunk to make room.
  - [x] Tracer plots and movie frames (Nov 3): the box's left, right and
    bottom sides moved in (100, 60, 70 pixels; the top and the title as
    before), the four ends printed in 12-pixel figures (`axis_text`,
    module strokes), each axis rounded out to clean ends first
    (`nice_ends`: two significant figures of the span), in bitwhiz's own
    units, no unit or axis name yet.
  - [x] The t-x diagrams (Nov 3): the box's left, right and bottom sides
    moved in (100, 60, 105 pixels), x and t rounded out to clean ends and
    printed as on the tracer plots, the color bar labeled with the
    window's ends (3 significant figures; the window itself not rounded,
    decided Nov 3).
  - [ ] Axis names and units, with the unit chosen to fit (decided Nov 3:
    with the labels, not before, so no scaled number appears without its
    unit). Lengths in the unit that keeps them under 1000 without
    exponents (Angstrom, nm, um, mm, cm, m, km), anything beyond that
    flagged and not plotted; pressure in GPa (or Pa with a prefix). The
    stroke font needs lower case for units, and mu.
- **PNG pictures** (distant future): bitmaps can not be truly see-through
  (a 32-bit BMP has alpha, but most viewers ignore it), so a "glass" look,
  or any picture laid over something else, needs PNG: zlib-deflated rows
  and CRCs (or stored, uncompressed blocks: simple, but as large as the
  BMPs). Also about 10 times smaller files.
- **Z-machine ramp drive by inverse problem:** fit a velocity profile's
  parameters (sinh-arcsinh, say) so the drive at an interface matches a
  measured ramp-wave drive.
- **Bayesian calibration** of equation-of-state parameters (C0, S1, G0) from
  velocity traces: thousands of fast, deterministic runs.
- **1D cylindrical and spherical geometry:** one exponent (alpha = 1, 2, 3)
  in cell volumes and face areas; the same database. Opens Sedov, Guderley
  and Noh in all three geometries.
- **2D:** a separate fork (`bitwhiz2d`, RZ Lagrangian with ALE), with 1D
  bitwhiz kept as its reference solution.
