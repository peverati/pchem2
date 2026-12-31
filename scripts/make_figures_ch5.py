"""Figures for chapter 5: energy levels and orbitals of the hydrogen atom.
Usage (from the project root): python3 scripts/make_figures_ch5.py img      (H_dens1 needs scikit-image)"""
import sys
from math import factorial
from scipy.special import eval_genlaguerre, sph_harm_y
from solid import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"


def radial(n, l, r):
    q = 2 * r / n; return np.sqrt((2 / n) ** 3 * factorial(n - l - 1) / (2 * n * factorial(n + l))) * np.exp(-q / 2) * q**l * eval_genlaguerre(n - l - 1, 2 * l + 1, q)


# ---------- energy levels ----------
fig, ax = new(0.9, 3.0); xs = {0: 0.0, 1: 1.1, 2: 3.1, 3: 6.0, 4: 9.8}
for n in range(1, 6):
    for l in range(n):
        for k in range(2 * l + 1):
            level(ax, -1 / (2 * n * n), xs[l] + 0.4 * k - 0.16, xs[l] + 0.4 * k + 0.16)
for n, y in zip(range(1, 6), (-0.5, -0.125, -0.066, -0.040, -0.014)):
    ax.text(13.45, y, f"$n={n}$", va="center", fontsize=8)
for l, name in enumerate("spdfg"):
    ax.text(xs[l] + 0.4 * l, -0.54, f"${name}$\n$\\ell={l}$" if l else "$s$\n$\\ell=0$", ha="center", va="top", fontsize=8, linespacing=1.1)
ax.plot([-0.8, 14.7], [0, 0], color=REF, ls=":", lw=1.0); ax.text(0.0, 0.008, "ionization limit, $E=0$", va="bottom", fontsize=8, color="#666666")
ax.set(xlim=(-0.8, 14.7), ylim=(-0.62, 0.045), xticks=[], yticks=[-0.5, -0.4, -0.3, -0.2, -0.1, 0], ylabel=r"$E/E_{\mathrm{h}}$"); ax.spines["bottom"].set_visible(False)
save(fig, f"{out}/H_levels.png")

# ---------- radial functions ----------
STATES = [(1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2)]; NODES = {(2, 0): [2], (3, 0): [(9 - 3 * 3**0.5) * 0.5, (9 + 3 * 3**0.5) * 0.5], (3, 1): [6]}
r = np.linspace(0, 15, 1501)
for name, f, ylab, ylim in (("H_r", lambda n, l: radial(n, l, r), r"$R_{n\ell}(r)/a_0^{-3/2}$", (-0.12, 0.8)), ("H_rpf", lambda n, l: r**2 * radial(n, l, r) ** 2, r"$r^2|R_{n\ell}(r)|^2\,a_0$", (-0.012, 0.56))):
    fig, ax = new(0.9, 2.6); zero(ax)
    for k, (n, l) in enumerate(STATES):
        ax.plot(r, f(n, l), **look(k + 1), label=f"${n}{'spd'[l]}$"); [ax.plot(x, 0, **point()) for x in NODES.get((n, l), [])]
    ax.set(xlabel="$r/a_0$", ylabel=ylab, xlim=(0, 15), ylim=ylim); ax.legend(ncol=2, handlelength=3.4); save(fig, f"{out}/{name}.png")

# ---------- real and imaginary parts of the complex orbitals: points on shells, one quarter cut away ----------
ROWS = [[(1, 0, 0)], [(2, 0, 0), (2, 1, -1), (2, 1, 0), (2, 1, 1)], [(3, 0, 0), (3, 1, -1), (3, 1, 0), (3, 1, 1)], [(3, 2, m) for m in range(-2, 3)]]; EXTENT = {1: 6, 2: 11, 3: 18}
CELL, ROW = 0.81, 0.98
rng = np.random.default_rng(5)
for p in ("Re", "Im"):
    fig = plt.figure(figsize=(5 * CELL, 4 * ROW + 0.02), layout="none"); H = fig.get_size_inches()[1]; triad(fig, 3.35, H - 0.75, 0.55)
    for i, row in enumerate(ROWS):
        for j, (n, l, m) in enumerate(row):
            L = EXTENT[n]; x, y = j * CELL, H - 0.02 - (i + 1) * ROW + 0.17; ax = panel(fig, x - 0.03, y - 0.03, CELL + 0.06, CELL + 0.06, L); label(fig, x + CELL / 2, y - 0.06, rf"$\psi_{{{n},{l},{m}}}$")
            R, T, F = 0.95 * L * rng.uniform(size=60000) ** 0.6, np.arccos(rng.uniform(-1, 1, 60000)), np.radians(-13) + 1.5 * np.pi * rng.uniform(size=60000)
            psi = radial(n, l, R) * sph_harm_y(l, m, T, F); psi = psi.real if p == "Re" else psi.imag
            if np.abs(psi).max() < 1e-9:
                ax.text2D(0.5, 0.5, "zero", transform=ax.transAxes, ha="center", va="center", fontsize=8, color="#666666"); continue
            v = psi / np.abs(psi).max(); v = np.sign(v) * np.abs(v) ** 0.6; keep = np.abs(v) > 0.03; rgba = SIGN_MAP(v[keep] / 2 + 0.5); rgba[:, 3] = np.clip(0.15 + 0.6 * np.abs(v[keep]), 0, 0.75)
            ax.scatter(R[keep] * np.sin(T[keep]) * np.cos(F[keep]), R[keep] * np.sin(T[keep]) * np.sin(F[keep]), R[keep] * np.cos(T[keep]), c=rgba, s=1.0, lw=0, depthshade=False)
    save(fig, f"{out}/H_{p}.png")

# ---------- real orbitals: 80% surfaces, clouds, and dots ----------
ORB = [[(1, 0, 0, "1s")], [(2, 1, 1, "2p_x"), (2, 1, -1, "2p_y"), (2, 1, 0, "2p_z")], [(3, 2, -2, "3d_{xy}"), (3, 2, -1, "3d_{yz}"), (3, 2, 0, "3d_{z^2}"), (3, 2, 1, "3d_{xz}"), (3, 2, 2, "3d_{x^2-y^2}")]]


def real_orbital(n, l, m, X, Y, Z):
    r = np.sqrt(X**2 + Y**2 + Z**2) + 1e-12; Yc = sph_harm_y(l, abs(m), np.arccos(Z / r), np.arctan2(Y, X)) * (-1) ** abs(m)      # without the (-1)^m: 2p_x is positive for x > 0
    return radial(n, l, r) * (Yc.real if m == 0 else np.sqrt(2) * (Yc.real if m > 0 else Yc.imag))


def grid(L, n):
    s = np.linspace(-L, L, n); return np.meshgrid(s, s, s, indexing="ij")


def surfaces(ax, n, l, m, L):
    f = real_orbital(n, l, m, *grid(L, 71)); d = np.sort((f**2).ravel())[::-1]; c = np.sqrt(d[np.searchsorted(np.cumsum(d), 0.8 * d.sum())]); scene(ax, (iso(f, c, L), POS, 1.0, True), (iso(-f, c, L), NEG, 1.0, True))


def cloud(ax, n, l, m, L):
    X, Y, Z = grid(1.3 * L, 51); f = real_orbital(n, l, m, X, Y, Z); d = f**2 / (f**2).max(); k = d > 0.008
    rgba = np.where((f[k] > 0)[:, None], (*to_rgb(POS), 1.0), (*to_rgb(NEG), 1.0)); rgba[:, 3] = np.clip(0.35 * d[k] ** 0.7, 0, 1); ax.scatter(X[k], Y[k], Z[k], c=rgba, s=2.6, lw=0, depthshade=False)


def dots(ax, n, l, m, L, rng=np.random.default_rng(6)):
    P = 1.5 * rng.uniform(-L, L, (3, 1500000)); f = real_orbital(n, l, m, *P); k = np.flatnonzero(rng.uniform(size=f.size) < f**2 / (f**2).max())[:3500]
    ax.scatter(*P[:, k], c=np.where((f[k] > 0)[:, None], to_rgb(POS), to_rgb(NEG)), s=0.55, lw=0, alpha=0.7, depthshade=False); print(f"{n},{l},{m}: {k.size} dots")


for name, draw in (("H_dens1", surfaces), ("H_dens2", cloud), ("H_dens3", dots)):
    fig = plt.figure(figsize=(5 * CELL, 3 * ROW + 0.02), layout="none"); H = fig.get_size_inches()[1]; triad(fig, 0.15, H - 0.75, 0.55)
    for i, row in enumerate(ORB):
        for j, (n, l, m, t) in enumerate(row):
            x, y = (2 - i + j) * CELL, H - 0.02 - (i + 1) * ROW + 0.17; draw(panel(fig, x - 0.03, y - 0.03, CELL + 0.06, CELL + 0.06, EXTENT[n], zoom=1.75 if name == "H_dens1" else 1.45), n, l, m, EXTENT[n]); label(fig, x + CELL / 2, y - 0.06, f"${t}$")
    save(fig, f"{out}/{name}.png")
