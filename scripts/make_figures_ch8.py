"""Figures for chapter 8: slits, uncertainty, tunneling. Usage (from the project root): python3 scripts/make_figures_ch8.py img"""
import sys
from matplotlib.patches import FancyBboxPatch
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
rng = np.random.default_rng(7)
y = np.linspace(-1, 1, 2000)                                               # position on the screen, arbitrary units
single = lambda y, shift=0.0: np.sinc((y - shift) / 0.45) ** 2             # first zeros at +/- 0.45
double = lambda y: single(y) * np.cos(np.pi * y / 0.12) ** 2


def strip(ax, I):
    ax.imshow(np.tile(I / I.max(), (60, 1)), extent=[-1, 1, 0, 1], cmap="gray", vmin=0, vmax=1, aspect="auto"); bare(ax)


def slits(ax, n, detector=False):
    canvas(ax, (0, 10), (-3.5, 3.0))
    arr(ax, (0.4, 0), (3.1, 0), lw=1.2); ax.text(1.65, 0.3, "source", ha="center", fontsize=8)
    gaps = [(-0.25, 0.25)] if n == 1 else [(-1.2, -0.7), (0.7, 1.2)]; edges = [-3] + [g for gap in gaps for g in gap] + [3]
    for lo, hi in zip(edges[::2], edges[1::2]):
        ax.add_patch(Rectangle((3.4, lo), 0.25, hi - lo, color=INK, lw=0))
    for lo, hi in gaps:
        for ang in np.linspace(-0.5, 0.5, 5):
            ax.plot([3.7, 9.2], [(lo + hi) / 2, (lo + hi) / 2 + ang * 3.6], color=tint(CYAN, 0.6), ls="-", lw=0.6)
    if detector:
        ax.add_patch(FancyBboxPatch((3.95, 0.62), 0.9, 0.66, boxstyle="round,pad=0.05", fc=tint(ORANGE, 0.45), ec=INK, lw=0.7, zorder=5)); ax.text(4.4, 0.95, "D", ha="center", va="center", fontsize=8, zorder=6)
    ax.add_patch(Rectangle((9.3, -2.8), 0.25, 5.6, fc=REGION, ec=INK, lw=0.6)); ax.text(9.95, -2.95, "screen", ha="right", va="top", fontsize=8)


# ---------- one and two slits ----------
fig, axd = plt.subplot_mosaic([["s1", "i1"], ["s1", "b1"], ["s2", "i2"], ["s2", "b2"]], figsize=(0.95 * TEXTWIDTH, 2.8), width_ratios=[1, 1.4], height_ratios=[5, 1, 5, 1])
for n, I in ((1, single(y)), (2, double(y))):
    slits(axd[f"s{n}"], n); axd[f"s{n}"].set_title(("one slit", "two slits")[n - 1])
    ax = axd[f"i{n}"]; density(ax, y, I); bare(ax, "left"); ax.set(ylabel="$I$", ylim=(0, 1.05), xlim=(-1, 1)); strip(axd[f"b{n}"], I)
axd["b2"].set_xlabel("position on the screen")
save(fig, f"{out}/Slits_patterns.png")

# ---------- electrons one at a time ----------
P = double(y); P = P / P.sum()
fig, axs = new(1.0, 1.5, 1, 4)
for ax, N in zip(axs, (20, 200, 2000, 20000)):
    ys = rng.choice(y, size=N, p=P) + rng.normal(0, 0.002, N); zs = rng.uniform(0, 1, N)
    ax.set_facecolor("black"); ax.scatter(ys, zs, s={20: 2.2, 200: 1.6, 2000: 0.5, 20000: 0.07}[N], color="white", lw=0); bare(ax); ax.set(xlim=(-1, 1), ylim=(0, 1), title=f"{N:,} electrons")
save(fig, f"{out}/Slits_buildup.png")

# ---------- which-way experiment ----------
shift, I_off = 0.03, double(y); I_on = 0.5 * (single(y, -shift) + single(y, shift))
fig, axs = new(1.0, 2.75, 3, 2, height_ratios=[2.0, 1.2, 0.3])
for c, (det, I, title) in enumerate(((False, I_off, "detector off: interference"), (True, I_on, "detector on: no interference"))):
    slits(axs[0, c], 2, det); axs[0, c].set_title(title); ax = axs[1, c]; density(ax, y, I)
    if det:
        ax.plot(y, 0.5 * single(y, shift), **look(3)); ax.plot(y, 0.5 * single(y, -shift), **look(4))
    bare(ax, "left"); ax.set(ylabel="$I$", ylim=(0, 1.05), xlim=(-1, 1)); strip(axs[2, c], I); axs[2, c].set_xlabel("position on the screen")
save(fig, f"{out}/Slits_whichway.png")

# ---------- position and momentum space ----------
x = np.linspace(-8, 8, 2000)
fig, axs = new(0.95, 2.8, 3, 2, sharex=True)
for row, sx in enumerate((2.0, 1.0, 0.4)):
    sp = 1 / (2 * sx)                                                      # hbar = 1
    for ax, s, var, k in ((axs[row, 0], sx, "x", 1), (axs[row, 1], sp, "p", 2)):
        r = np.exp(-x**2 / (2 * s**2)) / np.sqrt(2 * np.pi * s**2); col = COLORS[k - 1]
        ax.fill_between(x, r, color=tint(col, 0.15 if k == 1 else 0.3), lw=0); ax.plot(x, r, **look(k)); hh = r.max() * np.exp(-0.5)
        arr(ax, (-s, hh), (s, hh), SPECIAL, 0.9, 6, "<|-|>"); ax.text(s + 0.4, hh, f"$2\\sigma_{var}$", color=SPECIAL, va="center"); bare(ax, "bottom"); ax.set(ylim=(0, r.max() * 1.12), xlim=(-8, 8))
    axs[row, 1].text(1.03, 0.5, f"$\\sigma_x={sx}$\n$\\sigma_p={sp:.2f}$\n$\\sigma_x\\sigma_p=\\hbar/2$", transform=axs[row, 1].transAxes, va="center", fontsize=8.5)
axs[0, 0].set_title(r"position space: $|\psi(x)|^2$"); axs[0, 1].set_title(r"momentum space: $|\varphi(p)|^2$"); axs[2, 0].set_xlabel("$x$"); axs[2, 1].set_xlabel("$p$")
save(fig, f"{out}/Uncertainty_xp.png")

# ---------- tunneling through a rectangular barrier ----------
E, V0, l = 1.0, 2.0, 1.2                                                   # hbar = m = 1
k, kap = np.sqrt(2 * E), np.sqrt(2 * (V0 - E))
# psi_I = e^{ikx} + r e^{-ikx}; psi_II = Cp e^{kap x} + Cm e^{-kap x}; psi_III = t e^{ikx}
M = np.array([[-1, 1, 1, 0], [1j * k, kap, -kap, 0], [0, np.exp(kap * l), np.exp(-kap * l), -np.exp(1j * k * l)],
              [0, kap * np.exp(kap * l), -kap * np.exp(-kap * l), -1j * k * np.exp(1j * k * l)]], dtype=complex)
r, Cp, Cm, t = np.linalg.solve(M, np.array([1, 1j * k, 0, 0], dtype=complex))
xx = np.linspace(-12, 12, 3000)
psi = np.where(xx < 0, np.exp(1j * k * xx) + r * np.exp(-1j * k * xx), np.where(xx < l, Cp * np.exp(kap * xx) + Cm * np.exp(-kap * xx), t * np.exp(1j * k * xx)))
fig, ax = new(0.85, 1.9)
ax.axvspan(0, l, color=REGION, lw=0, zorder=-1); ax.text(l + 0.3, 2.3, "barrier, $V_0>E$", va="top"); zero(ax); ax.plot(xx, psi.real, **look(1))
ax.text(-6, -2.3, "incoming and reflected waves", ha="center", va="center", fontsize=8.5); ax.text(6.8, -2.3, f"transmitted wave, $|t|^2={abs(t)**2:.2f}$", ha="center", va="center", fontsize=8.5)
ax.set(xlim=(-12, 12), ylim=(-2.6, 2.4), xticks=[0, l], xticklabels=["0", "$l$"], yticks=[], xlabel="$x$", ylabel=r"$\mathrm{Re}\,\psi(x)$")
save(fig, f"{out}/Tunneling.png")
print("transmission", abs(t) ** 2, "reflection", abs(r) ** 2)
