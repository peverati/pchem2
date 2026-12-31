"""Small helpers for drawings and level diagrams (used with figstyle.py)."""
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle
from figstyle import *

DENSITY = tint(CYAN, 0.3)            # fill of probability densities


def canvas(ax, xlim, ylim, equal=False):
    """Axes without frame."""
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    if equal:
        ax.set_aspect("equal")
    return ax


def arr(ax, a, b, color=INK, lw=1.0, size=8, style="-|>", z=4, **kw):
    """Arrow from a to b (data coordinates)."""
    p = FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=size, lw=lw, color=color, shrinkA=0, shrinkB=0, zorder=z, **kw)
    ax.add_patch(p); return p


def density(ax, x, rho, base=0, fill=DENSITY, color=CYAN, lw=1.0):
    """Probability density: cyan line, light cyan fill."""
    ax.fill_between(x, base, base + rho, color=fill, lw=0); ax.plot(x, base + rho, color=color, ls="-", lw=lw)


def level(ax, y, x1, x2, color=BLACK, lw=1.4, **kw):
    """Horizontal energy level."""
    ax.plot([x1, x2], [y, y], color=color, ls="-", lw=lw, solid_capstyle="butt", **kw)


def spins(ax, x, y, n, dx, h, color=INK):
    """n = 1 or 2 electrons as half arrows centered on the level y (h: height, dx: distance)."""
    ax.annotate("", (x - (dx / 2 if n == 2 else 0), y + h / 2), (x - (dx / 2 if n == 2 else 0), y - h / 2), arrowprops=arrow(color, "-|>", 0.9, 6), zorder=6)
    if n == 2:
        ax.annotate("", (x + dx / 2, y - h / 2), (x + dx / 2, y + h / 2), arrowprops=arrow(color, "-|>", 0.9, 6), zorder=6)


def bare(ax, *keep):
    """Remove the ticks and the spines that are not in keep."""
    ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)


def zero(ax, y=0, **kw):
    ax.axhline(y, color=REF, ls=":", lw=0.7, zorder=0, **kw)
