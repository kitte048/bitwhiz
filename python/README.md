# python: the pictures

`bitwhiz_plots` draws a run's pictures and movie from the files the run left:
the history file (`<title>.hist`) and the tracer file (`<title>.tracers.csv`).
The kernel does not need it (`CHARTER.md`): bitwhiz runs without Python, and
until stage 6 of v2 (`doc/design/v2.md`) it also still draws its own bitmaps.

Needs Python 3.7 or later, NumPy, matplotlib 3.1 or later, and `ffmpeg` (with
libx264) for the movie. From the bitwhiz folder, after a run:
```
export PYTHONPATH=python
python3 -m bitwhiz_plots runs/me697_double_shock_2p00
python3 -m bitwhiz_plots runs/me697_double_shock_2p00 --theme ember
python3 -m bitwhiz_plots runs/me697_double_shock_2p00 --p-range 0 auto --u-range 0 2.2
python3 -m bitwhiz_plots my_run.hist --print 36 24 --caption "A few words"
```
`--help` lists every option. From Python: `bitwhiz_plots.draw_run(folder)`
returns the files it wrote and a note for each it could not.

| File | What | Size (pixels) |
|---|---|---|
| `<title>.tx_p.png`, `<title>.tx_u.png` | t-x diagrams of P and u, lab frame | 1800 × 1200 |
| `<title>.tr_<name>.png` | one tracer's velocity against time | 1200 × 810 |
| `<title>.mv_p.mp4` | the pressure movie, P against x | 1280 × 720 |
| `<title>.tx_p.print.pdf` | `--print W H`: one t-x diagram, W × H inches at 300 dpi | |

## What the pictures show
- **Three darks, told apart.** The page's ground is empty space: outside the
  material, and open spall (a broken cell at P = 0). Material at P = 0 is
  lighter than the ground. Material in tension is darker than at P = 0, and
  still lighter than the ground. The kernel's bitmaps also leave material no
  wave has reached white; here it has the color of P = 0, because that is its
  pressure.
- **Values are the kernel's.** A pixel is the mean over the cells on it, by
  length, with the faces where they are at that time (`input/README.md`,
  section 9b, "How a t-x diagram is drawn"). `make plots` compares the two,
  pixel by pixel.
- **Themes:** `boilermaker` (the default) and `ember`. Both rise steadily in
  lightness. A theme is one entry in `bitwhiz_plots/look.py`. The deck's
  `colormap` key names the kernel's bitmaps' colors only; it is not read here.

## The color range
The deck's keys keep their meaning: `plot_range = robust` (the least value to
the largest the run held for 50 cycles) or `full`, then `plot_p_lo`,
`plot_p_hi`, `plot_u_lo` and `plot_u_hi` as fractions of it. Fractions are
awkward when you know the number you want, so `--p-range LO HI` (GPa) and
`--u-range LO HI` (km/s) set the ends themselves; `auto` leaves an end to the
deck. Values beyond the range take its end colors. By default the pressure
range starts at the run's least pressure, so tension, the spall signal, shows;
`--p-range 0 auto` starts it at zero.

## The movie
`movie_frames = N` in the deck asks for the movie and sets its length, N/7 s,
as it always did. It now runs at 30 frames a second, each frame the snapshot
nearest its time, so a deck with few snapshots repeats some. The axes hold for
the whole movie.

## Any deck, not only the class problem
A page has to work for a deck nobody has written yet, so:
- a layer's name is drawn only where it fits inside its layer (a stack of thin
  foils shows its interfaces and not its names);
- numbers too small or large to read plainly put their power of ten in the
  axis's title, and wide ones move the plot area over;
- a line of text too long for the page shrinks to 70%, then is cut with an
  ellipsis;
- values that differ by round-off only get one color;
- the movie's clock has three figures of the run's length.

`make plots` draws eight decks made to break this (24 foils, microns and
nanoseconds, meters and milliseconds, a 0.2 m/s tap, 32-character names, ...)
and every deck in `input/`, and checks that no text overlaps or leaves the
page.

## The code
| Module | What |
|---|---|
| `data.py` | the files, the axes and color ranges, and a t-x diagram's pixels (NumPy only) |
| `look.py` | the themes, the ground, the font |
| `draw.py` | the pages, on matplotlib's own canvas (never pyplot) |
| `__main__.py` | the command line |

`fonts/` holds Inter Regular and Bold, version 4.0, unchanged (The Inter
Project Authors, https://github.com/rsms/inter; SIL Open Font License 1.1,
`fonts/LICENSE.txt`), so every machine draws the same page.

`make plots` checks all of it (`tests/plots_check.py`).
