"""What the pictures are drawn from: a run's files, and the rules that turn
them into values on a page. NumPy only; nothing here draws.

The rules are the kernel's own (src/modules/pics_mod.f95, src/drawings/
draw_tx.f95, input/README.md section 9b), and tests/plots_check.py compares
the two pixel by pixel while the kernel still draws."""
import csv, glob, os, re
import numpy as np

NHOLD = 50              # cycles a robust top is held
SPIKE = 0.02            # a max this far above it (of the range) is a spike
ZERO_FRAC = 1.0e-3      # |P| below this fraction of the largest is zero


class RunError(ValueError):
    """A run's file is missing, or is not what it should be."""


#*** The deck's picture keys.

DEFAULTS = {'movie_frames': 0, 'plot_range': 'robust', 'plot_u_lo': 0.0,
            'plot_u_hi': 1.0, 'plot_p_lo': 0.0, 'plot_p_hi': 1.0}


def deck_settings(text):
    """The picture keys of a deck (or of <title>.resolved), over their
    defaults. The kernel has already checked a deck it ran; a value that
    makes no sense here is an error all the same."""
    out, defines, block = dict(DEFAULTS), {}, None
    for line in text.splitlines():
        s = line.split('#')[0].strip()
        m = re.match(r'(?i)(begin|end)\s+(\w+)', s)
        if m:
            block = m.group(2).lower() if m.group(1).lower() == 'begin' else None
            continue
        m = re.match(r'(?i)define\s+(\w+)\s*=\s*(\S+)', s)
        if m:
            defines[m.group(1).lower()] = m.group(2)
            continue
        m = re.match(r'(\w+)\s*=\s*(\S+)', s)
        if not (m and block == 'output' and m.group(1).lower() in out):
            continue
        key, val = m.group(1).lower(), m.group(2).lower()
        val = defines.get(val, val)
        try:
            out[key] = (val if key == 'plot_range' else
                        int(val) if key == 'movie_frames' else float(val))
        except ValueError:
            raise RunError('%s = %s: not a number' % (key, val))
    if out['plot_range'] not in ('robust', 'full'):
        raise RunError('plot_range = %s: robust or full' % out['plot_range'])
    for v in 'up':
        lo, hi = out['plot_%s_lo' % v], out['plot_%s_hi' % v]
        if not 0.0 <= lo < hi <= 1.0:
            raise RunError('plot_%s_lo, plot_%s_hi = %g, %g: must be from 0 '
                           'to 1, lo below hi' % (v, v, lo, hi))
    if out['movie_frames'] != 0 and not 2 <= out['movie_frames'] <= 50:
        raise RunError('movie_frames = %d: 0, or 2 to 50' % out['movie_frames'])
    return out


#*** Axes and color ranges.

def nice_ends(lo, hi):
    """lo and hi rounded out to two significant figures of their span
    (module strokes, nice_ends)."""
    if not hi > lo:
        return lo, hi
    step = 10.0 ** (np.floor(np.log10(hi - lo)) - 1)
    return (float(np.floor(lo / step + 1e-9) * step),
            float(np.ceil(hi / step - 1e-9) * step))


def is_flat(lo, hi):
    """Do the values differ by round-off only?"""
    return not hi - lo > 1e-9 * max(abs(lo), abs(hi), 1.0)


def padded_ends(lo, hi):
    """The y axis of a curve: 5% beyond its values, then nice_ends. A curve
    flat to round-off gets a flat line's axis, not its round-off's."""
    pad = 0.05 * (max(abs(hi), 1.0) if is_flat(lo, hi) else hi - lo)
    return nice_ends(lo - pad, hi + pad)


def held_top(fmax, cycle):
    """The largest value the run held: the highest level the frames'
    maxima reach for at least NHOLD cycles in all, each frame standing for
    the cycles around it (module pics, held_top)."""
    fmax = np.asarray(fmax, float)
    if len(fmax) < 2:
        return float(fmax.max())
    gap = 0.5 * np.diff(np.asarray(cycle, float))
    w = np.zeros(len(fmax))
    w[:-1] += gap
    w[1:] += gap
    if w.sum() < 2 * NHOLD:
        return float(fmax.max())
    order = np.argsort(-fmax, kind='mergesort')
    first = np.searchsorted(np.cumsum(w[order]), NHOLD)
    return float(fmax[order][min(first, len(fmax) - 1)])


#*** A run's files.

class Run:
    """The files of one run: a folder, its .hist or its .deck.

    hist        True if there is a history file, and then:
    t, cycle    each frame's time (us) and cycle
    x, u        faces: position (mm), velocity (km/s), [frame, face]
    P, D        cells: pressure (GPa), damage (0 or 1), [frame, cell]
    layers      (name, material, first face, last face), from the left
    text        the history file's own notes (method, version, ...)
    tracers     name -> (where it is, times, velocities)
    settings    the deck's picture keys (deck_settings)"""

    def __init__(self, path, title=None):
        if os.path.isdir(path):
            self.folder = path
            if title is None:
                f = sorted(glob.glob(os.path.join(path, '*.hist')) or
                           glob.glob(os.path.join(path, '*.tracers.csv')))
                if len(f) != 1:
                    raise RunError('%s holds %s: name the run\'s title'
                                   % (path, 'no run' if not f else
                                      '%d runs' % len(f)))
                title = re.sub(r'\.(hist|tracers\.csv)$', '',
                               os.path.basename(f[0]))
        else:
            self.folder = os.path.dirname(path) or '.'
            title = title or re.sub(r'\.(hist|deck|resolved|tracers\.csv)$',
                                    '', os.path.basename(path))
        self.title = title
        self.settings = dict(DEFAULTS)
        for end in ('.resolved', '.deck'):
            if os.path.isfile(self.file(end)):
                with open(self.file(end), errors='replace') as fh:
                    self.settings = deck_settings(fh.read())
                break
        self.hist = os.path.isfile(self.file('.hist'))
        if self.hist:
            self._read_history(self.file('.hist'))
        self.tracers = {}
        if os.path.isfile(self.file('.tracers.csv')):
            self._read_tracers(self.file('.tracers.csv'))
        if not self.hist and not self.tracers:
            raise RunError('%s: no %s.hist and no %s.tracers.csv'
                           % (self.folder, title, title))

    def file(self, end):
        return os.path.join(self.folder, self.title + end)

    def _read_history(self, name):
        # The format is input/README.md, section 9.
        with open(name, 'rb') as fh:
            b = fh.read()
        head = np.dtype([('magic', 'S8'), ('version', '<i4'),
            ('header_bytes', '<i4'), ('frame_bytes', '<i4'),
            ('nframes', '<i4'), ('status', '<i4'), ('kmax', '<i4'),
            ('nvar', '<i4'), ('nlayer', '<i4'), ('method', 'S8'),
            ('order', '<i4'), ('text_bytes', '<i4'), ('spare', '<i4', (2,))])
        if len(b) < 64 or b[:6] != b'BWHIST':
            raise RunError(name + ' is not a bitwhiz history file')
        H = np.frombuffer(b, head, 1)[0]
        nv, nl, k = int(H['nvar']), int(H['nlayer']), int(H['kmax'])
        hb, tb = int(H['header_bytes']), int(H['text_bytes'])
        if H['version'] != 1:
            raise RunError('%s is format version %d; this reads version 1'
                           % (name, H['version']))
        if hb != 64 + 32 * nv + 72 * nl + tb or len(b) < hb:
            raise RunError(name + ' has a damaged header')
        V = np.frombuffer(b, np.dtype([('name', 'S8'), ('unit', 'S16'),
            ('where', '<i4'), ('type', '<i4')]), nv, 64)
        frame = np.dtype([('time', '<f8'), ('cycle', '<i4'),
                          ('frame', '<i4')] +
            [(v['name'].decode().strip(), '<f4' if v['type'] == 0 else 'i1',
              (k + 1 - int(v['where']),)) for v in V])
        # Whole frames on disk: a crashed run's header does not count them.
        n = (len(b) - hb) // frame.itemsize
        if frame.itemsize != H['frame_bytes'] or n < 1 or (
                H['nframes'] > 0 and H['nframes'] != n):
            raise RunError('%s: its frames are not what its header says'
                           % name)
        F = np.frombuffer(b, frame, n, hb)
        self.t, self.cycle = F['time'], F['cycle']
        self.x = F['XPOS'].astype(float)
        self.u, self.P = F['KMPS'], F['GPA']
        self.D = (F['DMG'] if 'DMG' in frame.names
                  else np.zeros(self.P.shape, 'i1'))
        L = np.frombuffer(b, np.dtype([('name', 'S32'), ('mat', 'S32'),
            ('first', '<i4'), ('last', '<i4')]), nl, 64 + 32 * nv)
        self.layers = [(l['name'].decode().strip(), l['mat'].decode().strip(),
                        int(l['first']) - 1, int(l['last'])) for l in L]
        self.method = H['method'].decode().strip()
        self.order = int(H['order'])
        text = b[hb - tb:hb].decode(errors='replace')
        self.text = {m.group(1): m.group(2).strip() for m in
                     re.finditer(r'(?m)^(\w+)\s*:(.*)$', text)}

    def _read_tracers(self, name):
        # Line 1 the columns, line 2 their long names, then the rows; '#'
        # starts the trailer, which says where each tracer is.
        with open(name, errors='replace', newline='') as fh:
            lines = fh.read().splitlines()
        body = [l for l in lines[2:] if l.strip() and not l.startswith('#')]
        cols = [c.strip() for c in next(csv.reader(lines[:1]), [])]
        if 'TIME' not in cols or not body:
            raise RunError(name + ' has no TIME column, or no rows')
        try:
            rows = np.array([l.split(',') for l in body], float)
            rows[:, len(cols) - 1]
        except (ValueError, IndexError):
            raise RunError(name + ' has a row that cannot be read')
        where = dict(re.findall(
            r'(?m)^# tracer \d+ (\S+) : (\S+, x0 = \S+ mm|\S+)',
            '\n'.join(lines)))
        for i, c in enumerate(cols):
            if c.startswith('KMPS.'):
                self.tracers[c[5:]] = (where.get(c[5:], ''),
                                       rows[:, cols.index('TIME')], rows[:, i])

    #*** What the t-x diagrams and the movie need.

    def x_axis(self):
        return nice_ends(float(self.x.min()), float(self.x.max()))

    def t_axis(self):
        last = float(self.t[-1])
        return (0.0, nice_ends(0.0, last)[1]) if last > 0 else (0.0, 1.0)

    def span(self, var):
        """min and top of u or P: the top by plot_range."""
        v = self.P if var == 'P' else self.u
        lo, hi = float(v.min()), float(v.max())
        if self.settings['plot_range'] == 'robust':
            top = held_top(v.max(axis=1), self.cycle)
            if hi - top > SPIKE * (top - lo):
                hi = top
        return lo, hi

    def window(self, var, ends=None):
        """The values the first and last color stand for: the deck's
        plot_*_lo and plot_*_hi as fractions of span(), or ends = (lo, hi)
        in km/s or GPa, either of them None to leave it to the deck. Values
        flat to round-off get one color, not a picture of the round-off."""
        lo, hi = self.span(var)
        if is_flat(lo, hi):
            lo, hi = padded_ends(lo, hi)
        f = [self.settings['plot_%s_%s' % (var.lower(), e)]
             for e in ('lo', 'hi')]
        out = [lo + f[0] * (hi - lo), lo + f[1] * (hi - lo)]
        for i, e in enumerate(ends or ()):
            if e is not None:
                out[i] = float(e)
        if not out[1] > out[0]:
            if ends and any(e is not None for e in ends):
                raise RunError('color range of %s, %g to %g: the first must '
                               'be the smaller' % (var, out[0], out[1]))
            out[1] = out[0] + 1.0       # nothing moves: one flat color
        return tuple(out)

    def open_spall(self):
        """Cells that are empty space: broken, and at P = 0."""
        P = np.abs(self.P)
        return (self.D == 1) & ~(P > ZERO_FRAC * P.max())


def paint(run, var, xedge, tedge, lut, ground, window, blank=None, ns=4):
    """A t-x diagram's pixels, uint8 [row, column, RGB], row 0 at the top.

    xedge (mm) and tedge (us, falling from the top row down) are the
    pixels' edges; lut the colormap's colors (0 to 255) and ground the
    color of empty space. As the kernel does it (draw_tx): each row is ns
    sub-rows in time. In each, the faces stand where they are at that
    time, between the two frames around it, and the cells hold the nearer
    frame's state. A pixel takes the mean over the colored cells on it (P
    the same across a cell, u linear between its faces), in proportion to
    their length, and shows the ground through the part they leave."""
    if blank is None:
        blank = run.open_spall()
    v = run.P if var == 'P' else run.u
    t, x, nf = run.t, run.x, len(run.t)
    lo, hi = window
    width = np.diff(xedge)
    nc, nk = len(lut) - 1, x.shape[1] - 1
    lut, ground = np.asarray(lut, float), np.asarray(ground, float)
    img = np.empty((len(tedge) - 1, len(width), 3), 'u1')
    for r in range(len(img)):
        row = np.zeros((len(width), 3))
        for s in range(ns):
            tt = tedge[r + 1] + (s + 0.5) / ns * (tedge[r] - tedge[r + 1])
            if tt > t[-1]:
                row += ground
                continue
            j = min(max(int(np.searchsorted(t, tt, 'right')) - 1, 0),
                    max(nf - 2, 0))
            if nf > 1:
                w = min(max((tt - t[j]) / (t[j + 1] - t[j]), 0.0), 1.0)
                xf, jn = (1 - w) * x[j] + w * x[j + 1], j + (w >= 0.5)
            else:
                xf, jn = x[0], 0
            dx = np.diff(xf)
            on = np.where(blank[jn], 0.0, 1.0)
            if var == 'P':
                a, slope = v[jn].astype(float), np.zeros(nk)
            else:
                f = v[jn].astype(float)
                a, slope = f[:-1], np.diff(f) / np.where(dx > 0, dx, 1.0)
            # Colored length, and the integral of v over it, from the left
            # free surface to every pixel edge; a pixel's is a difference.
            k = np.clip(np.searchsorted(xf, xedge, 'right') - 1, 0, nk - 1)
            d = np.clip(xedge - xf[k], 0.0, dx[k])
            len0 = np.concatenate(([0.0], np.cumsum(on * dx)))
            int0 = np.concatenate(([0.0], np.cumsum(
                on * dx * (a + 0.5 * slope * dx))))
            length = np.diff(len0[k] + on[k] * d)
            total = np.diff(int0[k] + on[k] * d * (a[k] + 0.5 * slope[k] * d))
            cover = np.clip(length / width, 0.0, 1.0)
            mean = total / np.where(length > 0, length, 1.0)
            c = np.clip((mean - lo) / (hi - lo), 0.0, 1.0)
            c = lut[np.floor(c * nc + 0.5).astype(int)]
            row += cover[:, None] * c + (1 - cover[:, None]) * ground
        img[r] = np.floor(row / ns + 0.5)
    return img
