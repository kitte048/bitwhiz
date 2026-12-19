"""Timing against the reference (the v2 branch's gate 6). Runs the class
problem (input/me697_double_shock_2p00.deck) at 20 and 80 zones/mm, CFL
0.5, to 3.5 us, with the output of the Dec 18, 2026 benchmark (one tracer
at the PDV face, every cycle; no snapshots), on the reference and on this
build, one thread, best of 3, and prints CPU seconds and nanoseconds per
cell-cycle; and this build once more with heartbeat_every = 100 (a
heartbeat line every 100 cycles). Usage, from the bitwhiz folder:

   python3 tests/timing.py build/reference/v1.9.2/bin/bitwhiz_release \\
      bin/bitwhiz_release

Timings carry a few percent of noise; read the trend, not the last digit."""
import os, re, sys, resource, shutil, subprocess, tempfile

REF, NEW = (os.path.abspath(a) for a in sys.argv[1:3])
DECK = open('input/me697_double_shock_2p00.deck').read()

def deck(res, every=1):
    t = DECK.replace('t_end       = 5.0', 't_end       = 3.5')
    t = t.replace('resolution = 35', 'resolution = %d' % res)
    t = t.replace('CFL    = 0.6', 'CFL    = 0.5')
    i = t.index(' Begin Output'); j = t.index(' End Output')
    hb = '  heartbeat_every = %d\n' % every if every > 1 else ''
    return t[:i] + ' Begin Output\n  tracer_dt = 0\n  tracer = pdv MatX:PMMA\n' + \
        hb + t[j:]

def cpu(exe, d):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(os.path.join(d, 'screen.out'), 'w') as o:
        rc = subprocess.call([exe, 'run.deck'], cwd=d, stdout=o, stderr=o)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    if rc:
        sys.exit('timing: %s failed in %s' % (exe, d))
    return r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime

def cycles(d):
    for line in open(os.path.join(d, 'screen.out')):
        if line.strip().startswith('Cycles') and ':' in line:
            return int(line.split(':')[1])

tmp = tempfile.mkdtemp()
print('%-9s %6s %8s %8s %8s %8s %7s %7s %7s %8s' % ('zones/mm', 'cells',
      'cycles', 'ref s', 'new s', 'new100 s', 'ref ns', 'new ns', 'new100',
      'new100/ref'))
for res in (20, 80):
    best = {}
    for tag, exe, every in (('ref', REF, 1), ('new', NEW, 1), ('new100', NEW, 100)):
        d = os.path.join(tmp, '%s_%d' % (tag, res)); os.makedirs(d)
        open(os.path.join(d, 'run.deck'), 'w').write(deck(res, every))
        best[tag] = min(cpu(exe, d) for _ in range(3))
        best[tag + 'c'] = cycles(d)
    cells = 27 * res            # Ta 3 + Al 4 + MatX 10 + PMMA 10 mm
    cyc = '%d' % best['newc'] if best['newc'] == best['refc'] else \
          '%d/%d' % (best['refc'], best['newc'])
    ns = lambda tag: 1e9 * best[tag] / (cells * best[tag + 'c'])
    print('%-9d %6d %8s %8.3f %8.3f %8.3f %7.1f %7.1f %7.1f %8.2f' % (res,
          cells, cyc, best['ref'], best['new'], best['new100'], ns('ref'),
          ns('new'), ns('new100'), best['new100'] / best['ref']))
shutil.rmtree(tmp)
