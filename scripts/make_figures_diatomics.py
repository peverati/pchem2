"""Figures for chapter 11: molecular orbital diagrams of N2 and O2, and maps of the sigma and pi orbitals from 2p.
Usage (from the project root): python3 scripts/make_figures_diatomics.py img
Bonding cyan, antibonding wine; positive wine, negative cyan, nodes indigo."""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"


def lev(ax, x, y, n, w, color=BLACK):
    level(ax, y, x - w / 2, x + w / 2, color); spins(ax, x, y, n, 0.2, 0.8) if n else None


def diagram(ax, title, mo, nval, note):
    canvas(ax, (-0.45, 6.5), (-3.4, 8.9)); ax.set_title(title, fontsize=9)
    s, p, xm = 0.0, 4.0, 2.9; filled = [(nval - 2 + 2 - i) // 3 for i in range(3)]
    for x in (0.6, 5.2):
        lev(ax, x, s, 2, 0.6); ax.text(x, s - 0.65, "$2s$", ha="center", va="top"); ax.text(x, p - 0.65, "$2p$", ha="center", va="top")
        for dx, n in zip((-0.44, 0, 0.44), filled):
            lev(ax, x + dx, p, n, 0.36)
    for name, (e, n) in mo.items():
        col = WINE if "*" in name else CYAN; at, off = (s, 0.32) if "2s" in name else (p, 0.65); half = 0.75 if isinstance(n, tuple) else 0.37
        if isinstance(n, tuple):
            lev(ax, xm - 0.4, e, n[0], 0.62, col); lev(ax, xm + 0.4, e, n[1], 0.62, col)
        else:
            lev(ax, xm, e, n, 0.7, col)
        for a, b in ((0.6 + off, xm - half), (5.2 - off, xm + half)):
            ax.plot([a, b], [at, e], color=REF, ls=":", lw=0.6, zorder=0)
        ax.text(xm + half + 0.1, e + 0.12, name, va="bottom", color=col, fontsize=8, bbox=dict(fc="white", ec="none", pad=0.2))
    ax.text(xm, -3.2, note, ha="center", va="center", fontsize=8, style="italic")


fig, axs = new(1.0, 3.1, 1, 2)
N2 = {r"$\sigma_g 2s$": (-1.6, 2), r"$\sigma_u^* 2s$": (1.1, 2), r"$\pi_u 2p$": (2.4, (2, 2)), r"$\sigma_g 2p$": (3.6, 2), r"$\pi_g^* 2p$": (6.0, (0, 0)), r"$\sigma_u^* 2p$": (8.0, 0)}
O2 = {r"$\sigma_g 2s$": (-1.6, 2), r"$\sigma_u^* 2s$": (1.0, 2), r"$\sigma_g 2p$": (2.2, 2), r"$\pi_u 2p$": (3.3, (2, 2)), r"$\pi_g^* 2p$": (5.4, (1, 1)), r"$\sigma_u^* 2p$": (7.9, 0)}
diagram(axs[0], r"N$_2$", N2, 5, "with $2s$–$2p$ mixing"); diagram(axs[1], r"O$_2$", O2, 6, "little $2s$–$2p$ mixing")
arr(axs[0], (-0.4, -3.3), (-0.4, 8.8), lw=0.8); axs[0].text(-0.5, 2.0, "$E$", ha="right", va="center")
save(fig, f"{out}/MO_N2_O2.png")

# ---------- sigma and pi orbitals from 2p ----------
R, zeta = 2.07, 1.95                                                       # N2 bond length (a0) and Slater exponent of N 2p
X, Z = np.meshgrid(np.linspace(-2.6, 2.6, 360), np.linspace(-3.6, 3.6, 460))
p2 = lambda c, zc: c * np.exp(-zeta * np.sqrt(X**2 + (Z - zc) ** 2))
pzA, pzB, pxA, pxB = p2(Z + R / 2, -R / 2), p2(Z - R / 2, R / 2), p2(X, -R / 2), p2(X, R / 2)
fig, axs = new(0.8, 2.75, 2, 2)
for ax, (f, t) in zip(axs.flat, [(pzA - pzB, r"$\sigma_g 2p$ (bonding)"), (pzA + pzB, r"$\sigma_u^* 2p$ (antibonding)"), (pxA + pxB, r"$\pi_u 2p$ (bonding)"), (pxA - pxB, r"$\pi_g^* 2p$ (antibonding)")]):
    m = np.abs(f).max(); ax.contourf(Z, X, f, levels=np.linspace(-m, m, 41), cmap=SIGN_MAP); ax.contour(Z, X, f, levels=[0], colors=SPECIAL, linewidths=1.0)
    ax.plot([-R / 2, R / 2], [0, 0], **mark(1, BLACK)); ax.set_title(t); ax.set_aspect("equal"); bare(ax, "top", "right", "left", "bottom")
save(fig, f"{out}/MO_2p_maps.png")
