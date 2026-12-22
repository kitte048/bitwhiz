"""python3 -m bitwhiz_plots <run>: a run's pictures from a shell. <run> is
its folder or one of its files. See python/README.md."""
import argparse, os, sys
from .data import Run, RunError
from .draw import draw_run, draw_tx
from .look import THEMES


def end(s):
    return None if s == 'auto' else float(s)


def main():
    p = argparse.ArgumentParser(prog='python3 -m bitwhiz_plots',
                                description='Draw a bitwhiz run\'s pictures.')
    p.add_argument('run', help='the run\'s folder, or one of its files')
    p.add_argument('--theme', default='boilermaker', choices=sorted(THEMES))
    p.add_argument('--p-range', nargs=2, type=end, metavar=('LO', 'HI'),
                   help='pressure colors, GPa; "auto" for either end')
    p.add_argument('--u-range', nargs=2, type=end, metavar=('LO', 'HI'),
                   help='velocity colors, km/s')
    p.add_argument('--out', help='write here, not in the run\'s folder')
    p.add_argument('--no-movie', action='store_true')
    g = p.add_argument_group('one t-x diagram for print (PDF)')
    g.add_argument('--print', dest='print_', nargs=2, type=float,
                   metavar=('W', 'H'), help='inches, for example 36 24')
    g.add_argument('--dpi', type=int, default=300)
    g.add_argument('--var', default='P', choices=['P', 'u'])
    g.add_argument('--caption')
    g.add_argument('--small', help='the small print under the caption')
    g.add_argument('--layers', help='the layers\' names, comma-separated')
    a = p.parse_args()
    try:
        run = Run(a.run)
        if a.print_:
            names = a.layers.split(',') if a.layers else None
            if names and len(names) != len(run.layers):
                raise RunError('--layers: the run has %d' % len(run.layers))
            out = os.path.join(a.out or run.folder, '%s.tx_%s.print.pdf'
                               % (run.title, a.var.lower()))
            files, notes = [draw_tx(run, a.var, out, a.theme,
                a.p_range if a.var == 'P' else a.u_range, a.print_, a.dpi,
                1.0, a.caption, a.small, names)], []
        else:
            files, notes = draw_run(run, None, a.theme, a.p_range, a.u_range,
                                    None, a.out, not a.no_movie)
    except (RunError, OSError) as e:
        sys.exit('bitwhiz_plots: %s' % e)
    for f in files:
        print(f)
    for n in notes:
        print('bitwhiz_plots: ' + n, file=sys.stderr)
    return 1 if notes else 0


sys.exit(main())
