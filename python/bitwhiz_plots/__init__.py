"""bitwhiz_plots: a run's pictures, drawn in Python from the files the run
left (python/README.md).

    import bitwhiz_plots as bp
    files, notes = bp.draw_run('runs/my_run')            # every picture
    files, notes = bp.draw_run('runs/my_run', theme='ember')

or from a shell, with this folder's parent on PYTHONPATH:

    python3 -m bitwhiz_plots runs/my_run --theme ember

Needs NumPy and matplotlib (3.1 or later), and ffmpeg for the movie.

D. E. Kittell (with Claude), 12/21/26."""
from .data import Run, RunError, deck_settings
from .draw import draw_run, draw_tx, draw_tracer, draw_movie
from .look import THEMES, colormap

__all__ = ['Run', 'RunError', 'deck_settings', 'draw_run', 'draw_tx',
           'draw_tracer', 'draw_movie', 'THEMES', 'colormap']
