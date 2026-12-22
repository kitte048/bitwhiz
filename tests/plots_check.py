#!/usr/bin/env python3
"""Check the Python pictures (python/bitwhiz_plots). 'make plots' runs
this; by hand, from the bitwhiz folder:

   python3 tests/plots_check.py bin/bitwhiz_release [folder for the pictures]

It runs decks on the executable, draws them, and checks

  - the themes: lightness (CIELAB L*) rises along every colormap, and the
    ground is darker than any of it;
  - THE KERNEL'S OWN PICTURES: the t-x diagrams bitwhiz draws in grayscale
    against the same pixels from Python, on decks with spall, tension, a
    color window and both methods, and every axis and color range the
    screen reports. First it shows that the comparison can fail;
  - the files: their sizes, the page's pixels against the ones computed,
    empty space, unshocked material and open spall told apart;
  - the movie: its frames, rate and size, and each frame's snapshot;
  - a deck and its .resolved read alike; a damaged or missing file is
    reported in words, a crashed run's whole frames are drawn, and a movie
    that fails costs nothing else.

Needs NumPy, matplotlib and Pillow (which matplotlib needs from 3.3) and
ffmpeg. The comparison with the kernel ends when the kernel stops drawing
(doc/design/v2.md, stage 6)."""
import glob, os, re, shutil, struct, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'python'))
import bitwhiz_plots as bp
from bitwhiz_plots import data, draw, look

EXE = os.path.abspath(sys.argv[1])
TMP = tempfile.mkdtemp()
KEEP = sys.argv[2] if len(sys.argv) > 2 else None
count = [0, 0]


def check(ok, what):
    count[not ok] += 1
    print('%s  %s' % ('pass' if ok else 'FAIL', what))
    sys.stdout.flush()


def refuses(f, word, what):
    try:
        f()
    except bp.RunError as e:
        check(word in str(e), '%s: "%s"' % (what, str(e).replace(TMP, '.')))
    else:
        check(False, what + ': no error')


def run_deck(name, edit=None, folder=None):
    """Run input/<name>.deck, edited; the folder and the screen."""
    d = os.path.join(TMP, folder or name)
    os.makedirs(d)
    with open(os.path.join(HERE, 'input', name + '.deck')) as fh:
        text = fh.read()
    with open(os.path.join(d, 'run.deck'), 'w') as fh:
        fh.write(edit(text) if edit else text)
    p = subprocess.run([EXE, 'run.deck'], cwd=d, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    if p.returncode:
        sys.exit('plots check: %s did not run' % name)
    return d, p.stdout.decode()


#*** 1. The themes.

def lightness(rgb):
    c = np.asarray(rgb, float)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    y = c.dot([0.2126729, 0.7151522, 0.0721750])
    return np.where(y > 216 / 24389.0, 116 * np.cbrt(y) - 16, 24389 / 27.0 * y)


ground = float(lightness(draw.to_rgb(look.INK)))
for name in sorted(bp.THEMES):
    cm = bp.colormap(name)
    L = lightness(cm(np.arange(cm.N))[:, :3])
    check((np.diff(L) > 0).all() and L[0] > ground + 8,
          'theme %s: L* rises from %.1f to %.1f; the ground is %.1f'
          % (name, L[0], L[-1], ground))


#*** 2. The kernel's pictures.

GRAY = np.repeat(np.arange(256.0)[:, None], 3, axis=1)
# draw_tx's plot area, pixels, and a part of it clear of frame and ticks.
XA, XB, YA, YB = 102.5, 1137.5, 42.5, 792.5
ROWS, COLS = slice(60, 780), slice(120, 1120)


def kernel_pixels(d, run, var):
    f = os.path.join(d, '%s.tx_%s.bmp' % (run.title, var.lower()))
    return np.asarray(Image.open(f).convert('RGB')).astype(int)[ROWS, COLS, 0]


def python_pixels(run, var, window):
    (xa, xb), (ta, tb) = run.x_axis(), run.t_axis()
    ex = xa + (np.arange(COLS.start, COLS.stop + 1) - XA) / (XB - XA) * (xb - xa)
    et = tb * (YB - np.arange(ROWS.start, ROWS.stop + 1)) / (YB - YA)
    blank = run.open_spall()
    if var == 'P':              # the kernel's white: not reached by a wave
        P = np.abs(run.P)
        blank = blank | ~np.logical_or.accumulate(
            P > data.ZERO_FRAC * P.max(), axis=0)
    return data.paint(run, var, ex, et, GRAY, [255.0] * 3, window,
                      blank)[:, :, 0].astype(int)


def gray(text):
    return re.sub(r'(?m)^(\s*colormap\s*=\s*)\w+', r'\1grayscale', text)


def pair(screen, label):
    m = re.search(re.escape(label) + r'\s*:\s*(\S+) to (\S+)', screen)
    return float(m.group(1)), float(m.group(2))


def near(a, b):                 # the screen gives 5 significant digits
    return all(abs(p - q) <= 6e-5 * max(abs(p), abs(q), 1e-6)
               for p, q in zip(a, b))


RUNS = {}
CASES = [('me697_double_shock_2p00', 'AV, spall'),
         ('u6_wave_wave', 'RS, a color window on u'),
         ('pulse_split_normal', 'AV, strong tension, a spike trimmed in u'),
         ('me697_hvrb_2p00', 'RS, a detonation, a spike trimmed in P')]
for i, (name, what) in enumerate(CASES):
    d, screen = run_deck(name, gray)
    run = RUNS[name] = bp.Run(d)
    for var in 'Pu':
        want = kernel_pixels(d, run, var)
        got = python_pixels(run, var, run.window(var))
        off = np.abs(want - got)
        if i == 0 and var == 'P':
            # Can it fail? A window 1% off; every cell one place over.
            lo, hi = run.window(var)
            a = np.abs(want - python_pixels(run, var, (lo, lo + 1.01 * (hi - lo))))
            keep, run.P = run.P, np.roll(run.P, 1, axis=1)
            b = np.abs(want - python_pixels(run, var, (lo, hi)))
            run.P = keep
            check(a.max() > 1 and b.max() > 1, 'the comparison can fail: a '
                  'window 1%% off differs by up to %d levels of 255, one cell '
                  'over by up to %d' % (a.max(), b.max()))
        check(off.max() <= 1, '%s (%s), %s: within %d level of the kernel\'s '
              '255 on %s pixels' % (name, what, var, off.max(),
                                    '{:,}'.format(off.size)))
    axes = [('x across (mm)', run.x_axis()), ('t up (us)', run.t_axis()),
            ('u colors (km/s)', run.window('u')),
            ('P colors (GPa)', run.window('P'))]
    if run.settings['movie_frames']:
        axes.append(('Movie P axis (GPa)', data.padded_ends(*run.span('P'))))
    for t in run.tracers:
        u = run.tracers[t][2]
        m = re.search(r'Tracer %s u .*y axis (\S+) to (\S+)' % t, screen)
        axes.append(((float(m.group(1)), float(m.group(2))),
                     data.padded_ends(u.min(), u.max())))
    bad = [a for a, v in axes
           if not near(pair(screen, a) if isinstance(a, str) else a, v)]
    check(not bad, '%s: the %d axes and ranges are the screen\'s%s'
          % (name, len(axes), ': not ' + str(bad) if bad else ''))
d, screen = run_deck('pulse_split_normal', lambda t: gray(t).replace(
    'Begin Output', 'Begin Output\n  plot_range = full\n  plot_p_lo = 0.2\n'
    '  plot_p_hi = 0.7', 1), 'full')
full = bp.Run(d)
check(near(pair(screen, 'u colors (km/s)'), full.window('u')) and
      near(pair(screen, 'P colors (GPa)'), full.window('P')) and
      np.abs(kernel_pixels(d, full, 'P') -
             python_pixels(full, 'P', full.window('P'))).max() <= 1,
      'plot_range = full, plot_p_lo and plot_p_hi: the kernel\'s')
check(full.window('P', (0, None)) == (0.0, full.window('P')[1]),
      'a range in GPa overrides one end and leaves the other')


#*** 3. The files.

name = 'me697_double_shock_2p00'
run, d = RUNS[name], os.path.join(TMP, name)
before = {f: open(os.path.join(d, f), 'rb').read() for f in os.listdir(d)}
out = os.path.join(TMP, 'pictures')
os.makedirs(out)
files, notes = bp.draw_run(run, out=out)
names = [os.path.basename(f) for f in files]
T = run.title
check(not notes and names == [T + e for e in ['.tx_p.png', '.tx_u.png',
      '.mv_p.mp4'] + ['.tr_%s.png' % t for t in run.tracers]] and
      len(run.tracers) == 4, 'the class deck: %d files' % len(names))
sizes = [Image.open(f).size for f in files if f.endswith('.png')]
check(sizes == [(1800, 1200)] * 2 + [(1200, 810)] * 4,
      't-x diagrams 1800 x 1200, tracer plots 1200 x 810')
check(before == {f: open(os.path.join(d, f), 'rb').read()
                 for f in os.listdir(d)}, 'the run\'s own files untouched')
check('matplotlib.pyplot' not in sys.modules, 'pyplot never loaded')

# The page: find the plot area by its own geometry, then look in it.
seen = {}
real = draw.paint
draw.paint = lambda *a, **k: seen.setdefault('img', real(*a, **k))
bp.draw_tx(run, 'P', os.path.join(out, 'again.png'))
draw.paint = real
page = np.asarray(Image.open(os.path.join(out, 'again.png')).convert('RGB'))
img = seen['img']
h, w = img.shape[:2]
spot = [(y, x) for y in range(20, 120) for x in range(60, 300)
        if (page[y + h // 2, x:x + w:97] == img[h // 2, ::97]).all(1).mean() > .9
        and (page[y:y + h:89, x + w // 2] == img[::89, w // 2]).all(1).mean() > .9]
same = max((page[y:y + h, x:x + w] == img).all(2).mean() for y, x in spot) \
    if spot else 0
check(same > 0.98, 'the page holds the computed pixels one for one (%.1f%%; '
      'the rest is under lines and names)' % (100 * same))
ink = np.round(np.array(draw.to_rgb(look.INK)) * 255)
(xa, xb), (ta, tb) = run.x_axis(), run.t_axis()


def at(x, t):
    return img[int((tb - t) / tb * h), int((x - xa) / (xb - xa) * w)].astype(float)


rest = at(15.0, 0.5)
check((at(22.0, 1.0) == ink).all() and np.abs(rest - ink).max() > 25,
      'empty space is the ground %s; material at P = 0 is not %s'
      % (ink.astype(int), rest.astype(int)))
gone = run.open_spall()
j = len(run.t) - 1
x = 0.5 * (run.x[j, 1:] + run.x[j, :-1])
k = np.argmax(np.where(gone[j], np.diff(run.x[j]), 0))
check(gone[j].any() and (at(x[k], run.t[j] * 0.999) == ink).all(),
      'open spall (%d cells at the end) is the ground\'s color' % gone[j].sum())
files2, _ = bp.draw_run(run, theme='ember', out=os.path.join(out),
                        movie=False)
check(not (np.asarray(Image.open(files2[0]).convert('RGB')) == page).all(),
      'theme ember draws another picture')


#*** 4. The movie.

def probe(f):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-map', '0:v', '-f',
                        'null', '-'], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT).stdout.decode()
    m = re.search(r'Video: (\w+).*?(\d{3,})x(\d+).*?([\d.]+) fps', s)
    n = re.findall(r'frame=\s*(\d+)', s)
    return m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4)), \
        int(n[-1])


got = probe(files[2])
check(got == ('h264', 1280, 720, 30.0, 150), 'the movie: %s, %d x %d, %g '
      'frames a second, %d frames' % got)
j = draw.movie_times(run)
tm = np.linspace(0, run.t[-1], len(j))
check((np.abs(run.t[j] - tm) <= np.abs(run.t[None, :] - tm[:, None]).min(1)
       + 1e-12).all() and j[0] == 0 and j[-1] == len(run.t) - 1,
      'each frame shows the snapshot nearest its time')
note = os.path.join(TMP, 'noff')
os.makedirs(note)
real, draw.shutil.which = draw.shutil.which, lambda f: None
f1, n1 = bp.draw_run(run, out=note)
draw.shutil.which = lambda f: '/bin/false' if os.path.exists('/bin/false') \
    else '/usr/bin/false'
f2, n2 = bp.draw_run(run, out=note)
draw.shutil.which = real
check(len(f1) == len(f2) == 6 and 'not installed' in n1[0] and
      'ffmpeg failed' in n2[0] and not glob.glob(note + '/*.mp4'),
      'no ffmpeg, or one that fails: a note, and every other picture')


#*** 5. Reading.

bad = []
for f in sorted(glob.glob(os.path.join(HERE, 'input', '*.deck'))):
    n = os.path.basename(f)[:-5]
    if n in RUNS:
        with open(os.path.join(TMP, n, 'run.deck')) as fh:
            if data.deck_settings(fh.read()) != RUNS[n].settings:
                bad.append(n)
s = data.deck_settings('define top = 0.5\nBegin bitwhiz\n Begin Output # x\n'
    '  PLOT_P_HI = Top\n  movie_frames = 7\n End Output\n Begin Run\n'
    '  plot_range = full\n End Run\nEnd bitwhiz\n# plot_u_lo = 0.3\n')
check(not bad and s == dict(data.DEFAULTS, plot_p_hi=0.5, movie_frames=7),
      'a deck reads as its .resolved does; defines, case, comments, blocks')
refuses(lambda: data.deck_settings('Begin Output\nplot_u_lo = 0.9\n'
        'plot_u_hi = 0.2\n'), 'lo below hi', 'a window upside down')
refuses(lambda: run.window('P', (5, 1)), 'smaller', 'a range upside down')
hist = before[T + '.hist']


def broken(b, title='x'):
    e = tempfile.mkdtemp(dir=TMP)
    with open(os.path.join(e, title + '.hist'), 'wb') as fh:
        fh.write(b)
    return e


refuses(lambda: bp.Run(broken(b'not one' * 20)), 'not a bitwhiz', 'not a .hist')
refuses(lambda: bp.Run(broken(hist[:1000])), 'damaged', 'half a header')
refuses(lambda: bp.Run(broken(hist[:-50])), 'header says', 'a frame cut short')
refuses(lambda: bp.Run(tempfile.mkdtemp(dir=TMP)), 'no run', 'an empty folder')
crashed = bytearray(hist[:-50])
crashed[20:28] = struct.pack('<2i', 0, 0)
r = bp.Run(broken(bytes(crashed)))
check(len(r.t) == len(run.t) - 1, 'a crashed run: its %d whole frames'
      % len(r.t))
only = tempfile.mkdtemp(dir=TMP)
shutil.copy(os.path.join(d, T + '.tracers.csv'), only)
check(len(bp.draw_run(only)[0]) == 4, 'no history file: the tracer plots alone')
one = len(hist) - len(run.t) * struct.unpack('<i', hist[16:20])[0]
r = bp.Run(broken(hist[:20] + struct.pack('<i', 1) +
                  hist[24:one + struct.unpack('<i', hist[16:20])[0]]))
check(len(r.t) == 1 and len(bp.draw_run(r)[0]) == 2, 'one frame draws')

#*** 6. The command line, and print.

env = dict(os.environ, PYTHONPATH=os.path.join(HERE, 'python'))


def cli(*a):
    p = subprocess.run([sys.executable, '-m', 'bitwhiz_plots'] + list(a),
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode()


e = tempfile.mkdtemp(dir=TMP)
rc, s = cli(d, '--out', e, '--no-movie', '--theme', 'ember', '--p-range', '0',
            'auto')
check(rc == 0 and len(os.listdir(e)) == 6, 'the command line: 6 pictures')
rc, s = cli(d, '--out', e, '--print', '9', '6', '--dpi', '100', '--layers',
            'tantalum,aluminum,material X,PMMA')
pdf = os.path.join(e, T + '.tx_p.print.pdf')
check(rc == 0 and open(pdf, 'rb').read(5) == b'%PDF-' and
      b'/MediaBox [ 0 0 648 432 ]' in open(pdf, 'rb').read(),
      '--print 9 6: a PDF of 9 x 6 inches')
rc, s = cli(TMP + '/nothing')
check(rc == 1 and 'Traceback' not in s, 'no such run: ' + s.strip()[-40:])

if KEEP:
    os.makedirs(KEEP, exist_ok=True)
    for f in files:
        shutil.copy(f, KEEP)
shutil.rmtree(TMP)
print('plots check: %d passed, %d failed (Python %s, matplotlib %s, NumPy %s)'
      % (count[0], count[1], sys.version.split()[0],
         __import__('matplotlib').__version__, np.__version__))
sys.exit(1 if count[1] else 0)
