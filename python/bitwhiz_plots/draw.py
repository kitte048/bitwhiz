"""The pictures: the t-x diagrams, the tracer plots and the pressure movie.

Drawn on matplotlib's own canvas, never through pyplot, so a notebook that
uses pyplot is left alone. The files, beside the run's own:

    <title>.tx_p.png, <title>.tx_u.png    t-x diagrams of P and u
    <title>.tr_<tracer>.png               velocity against time
    <title>.mv_p.mp4                      P against x, as the run goes"""
import os, re, shutil, subprocess
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, ScalarFormatter
from .data import Run, RunError, nice_ends, padded_ends, paint
from .look import (GOLD, INK, MIST, WHITE, colormap, font, theme_named)

NAMES = {'P': ('pressure', 'GPa'), 'u': ('velocity', 'km/s')}
POSITION, TIME = ('position  x', 'mm'), ('time  t', u'\u00b5s')
METHODS = {'AV': 'artificial viscosity', 'RS': 'Riemann solver'}
FPS = 30                    # the movie's frames a second
SECONDS = 1 / 7.0           # its length: this for each of movie_frames
CURVE = 2.0                 # curves, points
SMALLEST = 0.7              # a line of text shrinks this far, then is cut


#*** The page: a dark ground, a plot area, a line or two of text below.

def page(width, height, dpi, box):
    """A figure of width x height inches and its plot area, box = left,
    bottom, width, height as fractions, moved onto whole pixels."""
    fig = Figure(figsize=(width, height), dpi=dpi, facecolor=INK)
    FigureCanvasAgg(fig)
    W, H = int(round(width * dpi)), int(round(height * dpi))
    px = [int(round(b * n)) for b, n in zip(box, (W, H, W, H))]
    ax = fig.add_axes([px[0] / float(W), px[1] / float(H),
                       px[2] / float(W), px[3] / float(H)], facecolor=INK)
    for s in ax.spines.values():
        s.set_visible(False)
    return fig, ax, px[2], px[3]


def scale(axis, label, unit):
    """An axis's title. Numbers too small or large to read in plain figures
    get their power of ten here, once, and not on every tick."""
    top = max(abs(v) for v in axis.get_view_interval())
    if top == 0 or 0.01 <= top < 1e5:
        axis.set_major_formatter(ScalarFormatter(useOffset=False))
        return '%s  (%s)' % (label, unit)
    e = int(np.floor(np.log10(top) + 1e-9))
    axis.set_major_formatter(FuncFormatter(
        lambda v, _: ('%.6g' % (v / 10.0 ** e)).replace('-', u'\u2212')))
    power = str(e).translate({ord(c): u for c, u in zip(
        '-0123456789', u'\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075'
        u'\u2076\u2077\u2078\u2079')})
    return u'%s  (10%s %s)' % (label, power, unit)


def label_axes(ax, k, x=None, y=None):
    """The ticks' look, and the axes' titles: x, y = (words, unit). The
    limits must be set."""
    ax.tick_params(colors=MIST, length=4 * k, width=0.6 * k, pad=4 * k)
    ax.xaxis.set_major_locator(MaxNLocator(8, steps=[1, 2, 5, 10]))
    ax.yaxis.set_major_locator(MaxNLocator(7, steps=[1, 2, 5, 10]))
    if x:
        ax.set_xlabel(scale(ax.xaxis, *x), color=MIST,
                      fontproperties=font(10.5 * k), labelpad=6 * k)
    if y:
        ax.set_ylabel(scale(ax.yaxis, *y), color=MIST,
                      fontproperties=font(10.5 * k), labelpad=8 * k)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(font(9 * k))


def make_room(fig, ax, side='left'):
    """Move the plot area's side in, by whole pixels, if the y axis's
    numbers and title would run off that side of the page."""
    W = fig.bbox.width
    b = ax.yaxis.get_tightbbox(fig.canvas.get_renderer())
    over = (0.008 * W - b.x0) if side == 'left' else (b.x1 - 0.992 * W)
    if over <= 0:
        return 0.0
    over = np.ceil(over) / W
    p = ax.get_position()
    if side == 'left':
        ax.set_position([p.x0 + over, p.y0, p.width - over, p.height])
    else:
        ax.set_position([p.x0 - over, p.y0, p.width, p.height])
    return over


def text_width(fig, t):
    return t.get_window_extent(fig.canvas.get_renderer()).width


def fit(fig, t, room, tail=0):
    """Make a line of text no wider than room (pixels): smaller, as far as
    it can still be read, then cut, with an ellipsis before its last tail
    characters."""
    w = text_width(fig, t)
    if w <= room:
        return
    t.set_size(t.get_size() * max(room / w, SMALLEST))
    s = t.get_text()
    head, end = s[:len(s) - tail], s[len(s) - tail:]
    while head and text_width(fig, t) > room:
        head = head[:-1]
        t.set_text(head.rstrip() + u'\u2026' + end)


def footer(fig, k, left, base, caption, small):
    """The name, large; beside it what this is, and how it was made."""
    W = fig.bbox.width
    pt = k * fig.dpi / 72.0 / fig.bbox.height       # one point, k times
    name = fig.text(left, base, 'bitwhiz', color=WHITE,
                    fontproperties=font(26 * k, True), va='baseline')
    x = left + (text_width(fig, name) + 14 * k * fig.dpi / 72.0) / W
    for s, dy, size, color in ((caption, 11.5, 11.5, MIST), (small, -3, 9.5, GOLD)):
        t = fig.text(x, base + dy * pt, s, color=color,
                     fontproperties=font(size * k), va='baseline')
        fit(fig, t, (0.975 - x) * W)


def describe(run):
    """The small print: how the numbers were made."""
    m = METHODS.get(run.method, run.method)
    if run.order:
        m += ', order %d' % run.order
    s = [m, '{:,} cells'.format(run.P.shape[1]),
         '{:,} snapshots'.format(len(run.t))]
    v = run.text.get('version', '')
    if v:
        s.append('bitwhiz ' + v)
    return u' \u00b7 '.join(s)


def deck_caption(run):
    """The first line of text in the deck's comment box, or the title."""
    ran = os.path.join(run.folder, os.path.basename(
        run.text.get('deck', '')) if run.hist else '')
    f = run.file('.deck') if os.path.isfile(run.file('.deck')) else ran
    if os.path.isfile(f):
        with open(f, errors='replace') as fh:
            for line in fh:
                if not line.strip().startswith('#'):
                    break
                s = line.strip().strip('#* ')
                if s:
                    return s.rstrip('.')
    return run.title


def faces(run):
    """The layers' boundaries: the free surfaces and the interfaces."""
    return sorted({f for l in run.layers for f in l[2:]})


#*** The t-x diagrams.

def draw_tx(run, var, out, theme='boilermaker', ends=None, size=(12, 8),
            dpi=150, text=1.7, caption=None, small=None, layers=None):
    """A t-x diagram of var ('P' or 'u') into the file out (.png, .pdf).

    In the lab frame: every cell where it is at that time. ends = (lo, hi)
    sets the color range (Run.window). size (inches), dpi and text (a
    scale for the type and the lines, 1 on a page 18 inches wide) are for
    print; caption, small and layers replace the words on it."""
    if not run.hist:
        raise RunError('%s: no history file, so no t-x diagram' % run.title)
    k = text * size[0] / 18.0
    left, bottom = 0.045 + 0.015 * text, 0.085 + 0.05 * text
    right = 0.885 - 0.02 * (text - 1)
    fig, ax, nx, ny = page(size[0], size[1], dpi,
                           (left, bottom, right - 0.025 - left, 0.95 - bottom))
    (xa, xb), (ta, tb) = run.x_axis(), run.t_axis()
    lo, hi = run.window(var, ends)
    cax = fig.add_axes([right, ax.get_position().y0, 0.012,
                        ax.get_position().height], facecolor=INK)
    for s in cax.spines.values():
        s.set_visible(False)
    cax.yaxis.tick_right()
    cax.yaxis.set_label_position('right')
    cax.set_ylim(lo, hi)
    label_axes(cax, k, None, NAMES[var])
    cax.set_xticks([])
    ax.set_xlim(xa, xb)
    ax.set_ylim(ta, tb)
    label_axes(ax, k, POSITION, TIME)
    # The page first: the numbers set its margins, then the plot area its
    # pixels.
    make_room(fig, ax)
    p, over = ax.get_position(), make_room(fig, cax, 'right')
    ax.set_position([p.x0, p.y0, p.width - over, p.height])
    nx = int(round(ax.get_position().width * fig.bbox.width))
    cm = colormap(theme)
    lut = cm(np.arange(cm.N))[:, :3] * 255
    img = paint(run, var, np.linspace(xa, xb, nx + 1),
                np.linspace(tb, ta, ny + 1), lut,
                np.array(to_rgb(INK)) * 255, (lo, hi))
    ax.imshow(img, extent=(xa, xb, ta, tb), aspect='auto',
              interpolation='none')     # pixels already: no resampling
    for f in faces(run):
        ax.plot(run.x[:, f], run.t, color=MIST, lw=0.6 * k, alpha=0.55)
    ax.set_xlim(xa, xb)
    ax.set_ylim(ta, tb)
    # The layers' names, along the bottom, each inside its own layer.
    y = ta + 0.018 * (tb - ta)
    j = int(np.searchsorted(run.t, y + 0.01 * (tb - ta)).clip(0, len(run.t) - 1))
    for i, l in enumerate(run.layers):
        a, b = run.x[j, l[2]], run.x[j, l[3]]
        # Ink on a light color, mist on a dark one.
        col = int(np.clip((0.5 * (a + b) - xa) / (xb - xa) * nx, 0, nx - 1))
        light = img[int(0.97 * ny), col].dot([0.30, 0.59, 0.11]) > 120
        t = ax.text(0.5 * (a + b), y, layers[i] if layers else l[0],
                    color=INK if light else MIST, fontproperties=font(10 * k),
                    ha='center', va='bottom', alpha=0.9)
        if text_width(fig, t) > 0.9 * (b - a) / (xb - xa) * nx:
            t.remove()
    # The colors.
    cax.imshow(cm(np.linspace(1, 0, 1024))[:, None, :3], aspect='auto',
               extent=(0, 1, lo, hi), interpolation='bilinear')
    footer(fig, k, left, 0.025 + 0.012 * text, caption or deck_caption(run),
           small or describe(run))
    fig.savefig(out, dpi=dpi, facecolor=INK)
    return out


#*** The tracer plots.

def draw_tracer(run, name, out, theme='boilermaker', size=(8, 5.4), dpi=150):
    """A tracer's velocity against time, into the file out."""
    if name not in run.tracers:
        raise RunError('%s: no tracer %s' % (run.title, name))
    where, t, u = run.tracers[name]
    k = 1.35
    fig, ax, _, _ = page(size[0], size[1], dpi, (0.125, 0.16, 0.835, 0.70))
    ax.grid(color=MIST, alpha=0.10, lw=0.6 * k)
    ax.plot(t, u, color=theme_named(theme)['curve'], lw=CURVE,
            solid_joinstyle='round', clip_on=False)
    ax.set_xlim(*nice_ends(float(t[0]), float(t[-1])))
    ax.set_ylim(*padded_ends(float(u.min()), float(u.max())))
    label_axes(ax, k, TIME, ('velocity  u', 'km/s'))
    make_room(fig, ax)
    head = fig.text(0.125, 0.915, name, color=WHITE,
                    fontproperties=font(15 * k, True), va='baseline')
    fit(fig, head, 0.45 * fig.bbox.width)
    x = 0.125 + (text_width(fig, head) + 12 * k * dpi / 72.0) / fig.bbox.width
    s = re.sub(r'(\.\d*?)0+(?= mm)', r'\1', where).replace('. mm', ' mm')
    t = fig.text(x, 0.915, s, color=GOLD, fontproperties=font(9.5 * k),
                 va='baseline')
    fit(fig, t, (0.96 - x) * fig.bbox.width,
        len(s) - s.index(', x0') if ', x0' in s else 0)
    fig.savefig(out, dpi=dpi, facecolor=INK)
    return out


#*** The movie.

def movie_times(run):
    """The snapshot each movie frame shows: the one nearest its time."""
    n = max(2, int(round(run.settings['movie_frames'] * SECONDS * FPS)))
    tm = np.linspace(0.0, run.t[-1], n)
    j = np.searchsorted(run.t, tm).clip(1, max(len(run.t) - 1, 1))
    j = np.minimum(j, len(run.t) - 1)
    before = np.maximum(j - 1, 0)
    return np.where(tm - run.t[before] <= run.t[j] - tm, before, j)


def draw_movie(run, out, theme='boilermaker', caption=None, ffmpeg=None):
    """The pressure movie, P against x, into out (.mp4). The deck's
    movie_frames sets its length, as when the kernel drew that many
    frames for 7 a second; it now runs at 30 a second. Axes as the
    kernel's: they hold for the whole movie. Nothing is written but the
    MP4: the frames go to ffmpeg as they are drawn."""
    if not run.hist:
        raise RunError('%s: no history file, so no movie' % run.title)
    ffmpeg = ffmpeg or shutil.which('ffmpeg')
    if not ffmpeg:
        raise RunError('no movie: ffmpeg is not installed here')
    k = 1.35
    fig, ax, nx, _ = page(12.8, 7.2, 100, (0.075, 0.225, 0.895, 0.635))
    (xa, xb), (lo, hi) = run.x_axis(), run.span('P')
    ya, yb = padded_ends(lo, hi)
    ax.set_xlim(xa, xb)
    ax.set_ylim(ya, yb)
    ax.grid(color=MIST, alpha=0.10, lw=0.6 * k)
    label_axes(ax, k, POSITION, NAMES['P'])
    make_room(fig, ax)
    nx = ax.get_position().width * fig.bbox.width
    footer(fig, k, 0.075, 0.045, caption or deck_caption(run), describe(run))
    # What moves: the interfaces, the layers' names, P, and the clock.
    color = theme_named(theme)['curve']
    walls = LineCollection([], colors=MIST, linewidths=0.6 * k, alpha=0.55,
                           animated=True)
    ax.add_collection(walls)
    curve, = ax.plot([], [], color=color, lw=CURVE, animated=True,
                     solid_joinstyle='round')
    names = [ax.text(0, yb, l[0], color=MIST, fontproperties=font(10 * k),
                     ha='center', va='bottom', alpha=0.9, animated=True)
             for l in run.layers]
    clock = fig.text(0.97, 0.925, '', color=WHITE, ha='right', va='baseline',
                     fontproperties=font(15 * k, True), animated=True)
    canvas = fig.canvas
    canvas.draw()
    still = canvas.copy_from_bbox(fig.bbox)
    wide = [1.15 * text_width(fig, t) * (xb - xa) / nx for t in names]
    W, H = canvas.get_width_height()
    part = out[:-4] + '.part.mp4'
    cmd = [ffmpeg, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt',
           'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-an',
           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
           '-movflags', '+faststart', part]
    edge = faces(run)
    # Three figures of the run's length, whatever it is.
    places = int(np.clip(2 - np.floor(np.log10(max(run.t[-1], 1e-9))), 0, 9))
    try:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        try:
            for j in movie_times(run):
                x, P = run.x[j], run.P[j]
                canvas.restore_region(still)
                walls.set_segments([[(x[f], ya), (x[f], yb)] for f in edge])
                curve.set_data(0.5 * (x[1:] + x[:-1]), np.clip(P, ya, yb))
                clock.set_text(u'%.*f \u00b5s' % (places, run.t[j]))
                ax.draw_artist(walls)
                ax.draw_artist(curve)
                for t, l, w in zip(names, run.layers, wide):
                    a, b = x[l[2]], x[l[3]]
                    t.set_visible(b - a > w)
                    if t.get_visible():
                        t.set_x(0.5 * (a + b))
                        ax.draw_artist(t)
                ax.draw_artist(clock)
                p.stdin.write(bytes(canvas.buffer_rgba()))
        except (BrokenPipeError, ConnectionResetError):
            pass                            # ffmpeg says why, below
        _, err = p.communicate()
        if p.returncode or not os.path.getsize(part):
            why = err.decode(errors='replace').strip().split('\n')[-1]
            raise RunError('no movie: ffmpeg failed (%s)' % (why or 'no file'))
        os.replace(part, out)
    except OSError as e:
        raise RunError('no movie: ffmpeg failed (%s)' % e)
    finally:
        if os.path.exists(part):
            os.remove(part)
    return out


#*** Everything a run has.

def draw_run(where, title=None, theme='boilermaker', p_range=None,
             u_range=None, settings=None, out=None, movie=True):
    """Draw every picture a run has files for, and return (files, notes):
    the files written, in the order to show them, and a line for each that
    could not be (a movie without ffmpeg does not cost you the pictures).

    where      the run's folder, one of its files, or a Run
    p_range    (lo, hi) in GPa for the pressure's colors, and u_range in
               km/s for the velocity's; None (or a None inside) leaves it
               to the deck's plot_range and plot_* keys
    settings   picture keys to use instead of the deck's (deck_settings)
    out        the folder to write in (default: the run's)"""
    run = where if isinstance(where, Run) else Run(where, title)
    theme_named(theme)
    if settings:
        run.settings = dict(run.settings, **settings)
    base = os.path.join(out or run.folder, run.title)
    files, notes = [], []
    jobs = []
    if run.hist:
        jobs += [(draw_tx, (run, 'P', base + '.tx_p.png', theme, p_range)),
                 (draw_tx, (run, 'u', base + '.tx_u.png', theme, u_range))]
        if movie and run.settings['movie_frames']:
            jobs += [(draw_movie, (run, base + '.mv_p.mp4', theme))]
    for n in run.tracers:
        jobs += [(draw_tracer, (run, n, base + '.tr_' + n + '.png', theme))]
    for f, args in jobs:
        try:
            files.append(f(*args))
        except RunError as e:
            notes.append(str(e))
    return files, notes
