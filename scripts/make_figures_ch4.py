"""Figures for chapter 4: particle in a box, on a ring, and on a sphere; harmonic oscillator.
Usage (from the project root): python3 scripts/make_figures_ch4.py img"""
import sys
from math import factorial, pi
from matplotlib.collections import LineCollection
from numpy.polynomial.hermite import hermval
from scipy.special import sph_harm_y
from solid import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"


def signed(ax, x, psi, base):
    """Wave function: black line, filled dark red where positive and blue where negative."""
    ax.fill_between(x, base, base + psi, where=psi >= 0, color=POS, alpha=0.3, lw=0); ax.fill_between(x, base, base + psi, where=psi <= 0, color=NEG, alpha=0.35, lw=0); ax.plot(x, base + psi, **look(1))


# ---------- particle in a box ----------
x = np.linspace(0, 1, 601); fig, ax = new(0.8, 3.9)
for n in range(1, 6):
    E = n**2 / 2; psi = np.sin(n * pi * x); ax.plot([0, 1], [E, E], color=REF, ls=":", lw=0.7, zorder=0)
    signed(ax, x, 0.7 * psi, E); ax.plot(x, E + 0.95 * psi**2, **look(2)); ax.plot(np.arange(1, n) / n, [E] * (n - 1), **point())
    ax.text(1.04, E, rf"$\psi_{n}$", va="center")
for s in (0, 1):
    ax.plot([s, s], [0, 13.9], color=BLACK, ls="-", lw=1.6)
ax.set(xlim=(-0.01, 1.1), ylim=(0, 13.9), xticks=[0, 1], xticklabels=["0", "$a$"], xlabel="$x$", yticks=[n**2 / 2 for n in range(1, 6)], ylabel=r"$E/(\pi^2\hbar^2/ma^2)$"); ax.spines["bottom"].set_bounds(0, 1)
ax.plot([], [], **look(1), label=r"$\psi_n(x)$"); ax.plot([], [], **look(2), label=r"$|\psi_n(x)|^2$"); ax.plot([], [], **point(), label="node"); fig.legend(loc="outside upper center", ncol=3)
save(fig, f"{out}/PIB.png")

# ---------- harmonic oscillator ----------
x = np.linspace(-5, 5, 1001); fig, ax = new(0.9, 3.2)
ax.plot(x, x**2 / 2, color=REF, ls="-", lw=1.2)
for n in range(5):
    E = n + 0.5; psi = hermval(x, [0] * n + [1]) * np.exp(-(x**2) / 2) / np.sqrt(2**n * factorial(n) * np.sqrt(pi)); ax.plot([-5, 5], [E, E], color=REF, ls=":", lw=0.7, zorder=0)
    signed(ax, x, 0.6 * psi, E); ax.plot(x, E + 0.9 * psi**2, **look(2)); ax.text(5.15, E, rf"$\psi_{n}$", va="center")
    if n:
        ax.plot(np.polynomial.hermite.hermroots([0] * n + [1]), [E] * n, **point())
ax.text(3.33, 5.25, "$V(x)$", color="#666666", va="center"); ax.set(xlim=(-5, 5.5), ylim=(0, 5.45), xticks=[0], xlabel="$x$", yticks=[0.5, 1.5, 2.5, 3.5, 4.5], ylabel=r"$E/\hbar\omega$")
ax.plot([], [], **look(1), label=r"$\psi_n(x)$"); ax.plot([], [], **look(2), label=r"$|\psi_n(x)|^2$"); ax.plot([], [], **point(), label="node"); fig.legend(loc="outside upper center", ncol=3)
save(fig, f"{out}/HarmOsc.png")

# ---------- particle on a ring ----------
phi = np.linspace(0, 2 * pi, 721)
part = {"Re": lambda m: np.cos(m * phi), "Im": lambda m: np.sin(m * phi)}
nodes = {"Re": lambda m: [(k + 0.5) * pi / abs(m) for k in range(abs(m))], "Im": lambda m: [k * pi / abs(m) for k in range(abs(m))]}
NAME = lambda m: rf"$m_\ell={m}$".replace("-", "{-}")


def diameters(ax, m, p):
    for a in nodes[p](m) if m else []:
        ax.plot([-np.cos(a), np.cos(a)], [-np.sin(a), np.sin(a)], color=SPECIAL, ls="-", lw=0.7, zorder=1)


def polar(ax, m, p, lw=1.0):
    """Polar plot of one part: distance from the center = |value|, color = sign; nodes as diameters of the ring."""
    f = part[p](m); r = 0.88 * np.abs(f); ax.plot(np.cos(phi), np.sin(phi), color=BLACK, ls="-", lw=0.7); diameters(ax, m, p)
    for keep, c in ((f >= -1e-9, POS), (f <= 1e-9, NEG)):
        if np.abs(f).max() > 1e-6 and keep.any():
            ax.plot(np.where(keep, r * np.cos(phi), np.nan), np.where(keep, r * np.sin(phi), np.nan), color=c, ls="-", lw=lw)
    canvas(ax, (-1.06, 1.06), (-1.06, 1.06), equal=True)


def ring_grid(draw, name, three_d=False):
    """Five rows (m = 0, 1, -1, 2, -2), two columns (real and imaginary part)."""
    w, h, left = 0.86, 0.76, 0.48; fig = plt.figure(figsize=(2.25, 5 * h + 0.2), layout="none"); W, H = fig.get_size_inches()
    for j, t in enumerate(("real part", "imaginary part")):
        label(fig, left + (j + 0.5) * w, H - 0.1, t)
    for i, m in enumerate((0, 1, -1, 2, -2)):
        y = H - 0.2 - (i + 1) * h; label(fig, 0.02, y + h / 2, NAME(m), ha="left")
        for j, p in enumerate(("Re", "Im")):
            draw(panel(fig, left + j * w, y - 0.06, w, h + 0.12, 1.0, 28, -60, 1.55) if three_d else fig.add_axes([(left + j * w + 0.04) / W, (y + 0.03) / H, (w - 0.08) / W, (h - 0.06) / H]), m, p)
    save(fig, f"{out}/{name}.png")


def heights(ax, m, p):
    f = 0.55 * part[p](m); xy = np.cos(phi), np.sin(phi); ax.plot(*xy, 0 * phi, color=BLACK, ls="-", lw=0.8, zorder=4)
    if np.abs(f).max() > 1e-6:
        F, T = np.meshgrid(phi[::6], np.linspace(0, 1, 8)); Z = T * (0.55 * (np.cos(m * F) if p == "Re" else np.sin(m * F))); c = np.where((centers(Z) >= 0)[:, None], to_rgb(POS), to_rgb(NEG))
        scene(ax, (quads(np.cos(F), np.sin(F), Z), c, 0.3, False))
        for keep, col in ((f >= -1e-9, POS), (f <= 1e-9, NEG)):
            if keep.any():
                ax.plot(*xy, np.where(keep, f, np.nan), color=col, ls="-", lw=1.1, zorder=5)
        for a in nodes[p](m) if m else []:
            for s in (1, -1):
                ax.plot([s * np.cos(a)], [s * np.sin(a)], [0], **{**point(), "markersize": 2.6, "zorder": 6})


def above(ax, m, p):
    f = part[p](m); P = np.column_stack([np.cos(phi), np.sin(phi)]); diameters(ax, m, p)
    ax.add_collection(LineCollection(np.stack([P[:-1], P[1:]], 1), colors=SIGN_MAP((f[1:] + 1) / 2), linewidths=3.0, capstyle="butt")); ax.plot(1.07 * P[:, 0], 1.07 * P[:, 1], color=BLACK, ls="-", lw=0.4); ax.plot(0.93 * P[:, 0], 0.93 * P[:, 1], color=BLACK, ls="-", lw=0.4)
    canvas(ax, (-1.12, 1.12), (-1.12, 1.12), equal=True)


ring_grid(heights, "PIR_3d", True); ring_grid(above, "PIR_top"); ring_grid(polar, "PIR_polar")

fig, ax = new(0.9, 4.1); size = 2.1
for m in range(-4, 5):
    xc = 0 if m == 0 else np.sign(m) * 2.2; E = m * m; level(ax, E, xc - (0.45 if m == 0 else 1.15), xc + (0.45 if m == 0 else 1.15))
    for k, p in enumerate(["Re"] if m == 0 else ["Re", "Im"]):
        cx = xc + (0 if m == 0 else (-0.58, 0.58)[k]); a = ax.inset_axes([cx - 0.5, E + 0.15, 1.0, size], transform=ax.transData); polar(a, m, p, 0.8)
        if abs(m) == 4 or m == 0:
            ax.text(cx, E + 0.3 + size, "real" if p == "Re" else "imaginary", ha="center", va="bottom", fontsize=7.5)
    ax.text(xc + (0.53 if m == 0 else np.sign(m) * 1.25), E, NAME(m), ha="left" if m >= 0 else "right", va="center", fontsize=8)
ax.set(xlim=(-4.75, 4.35), ylim=(-0.5, 19.2), xticks=[], yticks=[0, 1, 4, 9, 16], ylabel=r"$E/(\hbar^2/2mr^2)$"); ax.spines["bottom"].set_visible(False)
save(fig, f"{out}/PIR_levels.png")

# ---------- particle on a sphere: levels ----------
fig, ax = new(0.9, 2.9)
for l in range(5):
    E = l * (l + 1)
    for m in range(-l, l + 1):
        level(ax, E, m - 0.4, m + 0.4); ax.text(m, E - 0.35, f"${m}$", ha="center", va="top", fontsize=8)
    ax.text(l + 0.55, E, rf"$\ell={l}$", va="center"); ax.text(-l - 0.55, E, r"$m_\ell$:", ha="right", va="center" if l == 0 else "center", fontsize=8)
ax.set(xlim=(-5.3, 5.3), ylim=(-1.9, 21), xticks=[], yticks=[0, 2, 6, 12, 20], ylabel=r"$E/(\hbar^2/2I)$"); ax.spines["bottom"].set_visible(False)
save(fig, f"{out}/SH_levels.png")

# ---------- spherical harmonics on the sphere and as polar surfaces ----------
T, F = np.meshgrid(np.linspace(0, pi, 73), np.linspace(0, 2 * pi, 145)); U = np.sin(T) * np.cos(F), np.sin(T) * np.sin(F), np.cos(T)
CELL, ROW = 0.81, 0.98


def pyramid(draw, name, text, lim=1.0, zoom=1.5):
    fig = plt.figure(figsize=(5 * CELL, 3 * ROW + 0.02), layout="none"); H = fig.get_size_inches()[1]; triad(fig, 0.15, H - 0.75, 0.55)
    for l in range(3):
        for m in range(-l, l + 1):
            x, y = (2 + m) * CELL, H - 0.02 - (l + 1) * ROW + 0.17; draw(panel(fig, x - 0.03, y - 0.03, CELL + 0.06, CELL + 0.06, lim, zoom=zoom), l, m); label(fig, x + CELL / 2, y - 0.06, text(l, m), fontsize=7.5)
    save(fig, f"{out}/{name}.png")


def nodal(l, m, p, L=1.0):
    """Nodal planes and cones of one part of a spherical harmonic."""
    s = np.linspace(-L, L, 41); A, B = np.meshgrid(s, s); faces = []
    if (l - abs(m)) % 2:
        faces.append(quads(A, B, 0 * A))
    for a in ([(k + 0.5) * pi / abs(m) for k in range(abs(m))] if p == "Re" else [k * pi / abs(m) for k in range(abs(m))]) if m else []:
        faces.append(quads(A * np.cos(a), A * np.sin(a), B))
    if l == 2 and m == 0:
        q, r = np.meshgrid(np.linspace(0, 2 * pi, 61), np.linspace(0, 1.15 * L, 25)); t = np.arccos(1 / np.sqrt(3)); faces += [quads(r * np.sin(t) * np.cos(q), r * np.sin(t) * np.sin(q), s_ * r * np.cos(t)) for s_ in (1, -1)]
    return np.concatenate(faces) if faces else np.zeros((0, 4, 3))


def empty(ax, l):
    ax.text2D(0.5, 0.5, "zero", transform=ax.transAxes, ha="center", va="center", fontsize=8, color="#666666")


def on_sphere(p):
    def draw(ax, l, m):
        Y = sph_harm_y(l, m, T, F); Y = Y.real if p == "Re" else Y.imag; top = np.abs(Y).max()
        empty(ax, l) if top < 1e-9 else scene(ax, (0.92 * quads(*U), SIGN_MAP(centers(Y / top) / 2 + 0.5), 1.0, True))
    return draw


def deformed(p):
    def draw(ax, l, m):
        Y = sph_harm_y(l, m, T, F); Y = Y.real if p == "Re" else Y.imag; top = np.abs(Y).max()
        if top < 1e-9:
            return empty(ax, l)
        R = 0.95 * np.abs(Y) / top; c = np.where((centers(Y) >= 0)[:, None], to_rgb(POS), to_rgb(NEG)); scene(ax, (quads(*(R * u for u in U)), c, 1.0, True), (nodal(l, m, p, 0.85), SPECIAL, 0.22, False))
    return draw


def probability(ax, l, m):
    Y = np.abs(sph_harm_y(l, m, T, F)) ** 2; scene(ax, (0.92 * quads(*U), PROBABILITY(centers(Y / Y.max())), 1.0, True))


LM = lambda l, m: rf"$\ell={l},\ m_\ell={m}$".replace("=-", "={-}")
for p in ("Re", "Im"):
    pyramid(on_sphere(p), f"SH_{p}", LM); pyramid(deformed(p), f"SH_{p}_def", LM)
pyramid(probability, "SH_abs", lambda l, m: rf"$|Y_{l}^{{{m}}}|^2$")
