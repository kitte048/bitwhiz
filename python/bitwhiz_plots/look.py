"""The look every picture shares: the themes, the ground and the type.

A theme is one entry of THEMES: its colormap's stops (evenly spaced, linear
in sRGB) and the color of its curves. Every stop is lighter than the one
before it (CIELAB L*), so more is always lighter, in print and to a
colorblind reader; tests/plots_check.py checks that. The ground is darker
than the first stop, so empty space is never mistaken for material."""
import os
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.font_manager import FontProperties

INK = '#07090D'         # the ground: no material here
MIST = '#C9D3DD'        # axes, labels, interfaces
GOLD = '#CFB991'        # the small print
WHITE = '#FFFFFF'

THEMES = {
    'boilermaker': {
        'stops': ['#1A2532', '#1C3348', '#1F4A5E', '#256068', '#3F7C72',
                  '#8C9A5E', '#C9A552', '#E2C27A', '#F5E6C4'],
        'curve': '#E2C27A'},
    'ember': {
        'stops': ['#1A1F2B', '#25234A', '#3E2563', '#6A2C6E', '#9A3A68',
                  '#C8555A', '#E5824A', '#F0B04E', '#F6D98C', '#FFF7E3'],
        'curve': '#F0B04E'},
}

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')


def theme_named(name):
    if name not in THEMES:
        raise ValueError('no theme "%s"; there are: %s'
                         % (name, ', '.join(sorted(THEMES))))
    return THEMES[name]


def colormap(name):
    return LinearSegmentedColormap.from_list(
        'bitwhiz_' + name, theme_named(name)['stops'], N=1024)


def font(size, bold=False):
    # Inter, from this package, so every machine draws the same picture.
    # A copy without the fonts still draws, in matplotlib's own.
    f = os.path.join(FONTS, 'Inter-Bold.ttf' if bold else 'Inter-Regular.ttf')
    if os.path.isfile(f):
        return FontProperties(fname=f, size=size)
    return FontProperties(size=size, weight='bold' if bold else 'normal')
