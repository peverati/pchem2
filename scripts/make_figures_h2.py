"""Figures for chapter 11: coordinates and molecular orbital diagrams of H2+ and H2.
Usage (from the project root): python3 scripts/make_figures_h2.py img
Bonding cyan, antibonding wine. Nuclei wine (positive), electrons cyan (negative)."""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"


def geometry(two, name):
    fig, ax = new(0.55, 1.6); canvas(ax, (-0.8, 6.8), (-1.2, 3.9), equal=True)
    A, B = (0.0, 0.0), (6.0, 0.0); dash = dict(color=REF, ls=LONG, lw=0.8)
    ax.plot([0, 6], [0, 0], color=BLACK, ls="-", lw=1.2); ax.text(3, -0.25, "$R$", ha="center", va="top")
    if two:
        e1, e2 = (1.6, 2.4), (4.0, 3.0)
        for e, n, lab, pos, ha in ((e1, A, "$r_{1A}$", (0.6, 1.3), "right"), (e1, B, "$r_{1B}$", (4.35, 1.15), "left"), (e2, A, "$r_{2A}$", (1.75, 1.1), "left"), (e2, B, "$r_{2B}$", (5.2, 1.6), "left")):
            ax.plot([e[0], n[0]], [e[1], n[1]], **dash); ax.text(*pos, lab, ha=ha, va="center", bbox=dict(fc="white", ec="none", pad=0.4))
        ax.plot([e1[0], e2[0]], [e1[1], e2[1]], color=CYAN, ls="-", lw=1.0); ax.text(2.75, 2.85, "$r_{12}$", color=CYAN, ha="center", va="bottom")
        for (x, y), lab in ((e1, "1"), (e2, "2")):
            ax.plot(x, y, **{**mark(1, CYAN), "markersize": 5}); ax.text(x, y + 0.25, lab, color=CYAN, ha="center", va="bottom")
    else:
        P = (2.6, 2.6)
        for n, lab, x, ha in ((A, "$r_A$", 1.1, "right"), (B, "$r_B$", 4.5, "left")):
            ax.plot([n[0], P[0]], [n[1], P[1]], **dash); ax.text(x, 1.35, lab, ha=ha, va="center")
        ax.plot(*P, **{**mark(1, CYAN), "markersize": 5}); ax.text(P[0], P[1] + 0.25, "electron", color=CYAN, ha="center", va="bottom")
    for (x, y), lab in ((A, "A"), (B, "B")):
        ax.plot(x, y, **{**mark(1, WINE), "markersize": 7}); ax.text(x, y - 0.35, lab, ha="center", va="top")
    save(fig, f"{out}/{name}")


def mo_diagram(n_el, name, title, lab_b, lab_a):
    fig, ax = new(0.6, 2.1); canvas(ax, (-1.2, 7.0), (-2.6, 3.1)); ax.set_title(title, fontsize=9)
    Eb, Ea, w = -1.6, 2.2, 1.2                                             # antibonding goes up more than bonding goes down (S > 0)
    for x, lab in ((0, "$1s$ (A)"), (6, "$1s$ (B)")):
        level(ax, 0, x - w / 2, x + w / 2); ax.text(x, -0.2, lab, ha="center", va="top")
        s = 1 if x == 0 else -1
        for E in (Eb, Ea):
            ax.plot([x + s * w / 2, 3 - s * w / 2], [0, E], color=REF, ls=":", lw=0.7)
    level(ax, Eb, 3 - w / 2, 3 + w / 2, CYAN); level(ax, Ea, 3 - w / 2, 3 + w / 2, WINE)
    ax.text(3, Eb - 0.4, "bonding, " + lab_b, ha="center", va="top", color=CYAN); ax.text(3, Ea + 0.2, "antibonding, " + lab_a, ha="center", va="bottom", color=WINE)
    spins(ax, 3, Eb, n_el, 0.3, 0.7); arr(ax, (-1.05, -2.5), (-1.05, 3.0), lw=0.8); ax.text(-1.2, 0.25, "$E$", ha="right", va="center")
    save(fig, f"{out}/{name}")


geometry(False, "H2p_geometry.png"); geometry(True, "H2_geometry.png")
mo_diagram(1, "H2p_MO.png", r"$\mathrm{H}_2^+$", r"$\varphi_+$", r"$\varphi_-$"); mo_diagram(2, "H2_MO.png", r"$\mathrm{H}_2$", r"$\sigma_g$", r"$\sigma_u^*$")
