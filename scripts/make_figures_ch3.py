"""Figures for chapter 3: plane waves and wave packets. Usage (from the project root): python3 scripts/make_figures_ch3.py img
Real part black (solid), imaginary part wine (short dashes), |psi| and |psi|^2 cyan."""
import sys
from matplotlib.patches import Polygon
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"

# ---------- plane wave: real part in the vertical plane, imaginary part in a horizontal plane drawn in perspective ----------
L = 4 * np.pi
x = np.linspace(0, L, 800); re, im = np.cos(2 * x), np.sin(2 * x)
dx, dy = 0.55, 0.36                                                       # oblique projection of the depth
X, Y = x + dx * im, dy * im
fig, (ax, ax2) = new(0.85, 2.75, 2, 1, height_ratios=[1.75, 1])
canvas(ax, (-1.6, L + 1.6), (-1.3, 1.75)); ax2.set_xlim(-1.6, L + 1.6)
ax.add_patch(Polygon([(0, -1.25), (L, -1.25), (L, 1.25), (0, 1.25)], fc="#F7F7F7", ec="#CCCCCC", lw=0.5, zorder=0))
ax.add_patch(Polygon([(-dx, -dy), (L - dx, -dy), (L + dx, dy), (dx, dy)], fc="#EAEAEA", ec="#BBBBBB", lw=0.5, zorder=0.5))
ax.fill(np.r_[X, L, 0], np.r_[Y, 0, 0], color=WINE, alpha=0.2, lw=0, zorder=1)
i, = ax.plot(X, Y, **look(3), zorder=2, label=r"imaginary part, $\sin(kx)$ (horizontal)")
ax.fill_between(x, re, color=BLACK, alpha=0.12, lw=0, zorder=3)
r, = ax.plot(x, re, **look(1), zorder=4, label=r"real part, $\cos(kx)$ (vertical)")
arr(ax, (0, 0), (L + 1.0, 0), lw=0.7, size=7); ax.text(L + 1.1, 0, "$x$", va="center")
arr(ax, (-0.45, 0), (-0.45, 1.3), BLACK, 0.8, 7); ax.text(-0.6, 1.1, r"$\mathrm{Re}\,\psi$", ha="right")
arr(ax, (-0.45, 0), (-0.45 + 1.7 * dx, 1.7 * dy), WINE, 0.8, 7); ax.text(-0.62, 0.42, r"$\mathrm{Im}\,\psi$", color=WINE, ha="right")
ax.legend(handles=[r, i], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.1), columnspacing=1.2)
density(ax2, x, np.ones_like(x)); ax2.set(ylabel=r"$|\psi(x)|^2$", ylim=(0, 1.5), xticks=[], yticks=[0, 1], xlabel="$x$ (the wave continues forever in both directions)")
save(fig, f"{out}/FP_planewave.png")

# ---------- building a wave packet ----------
x = np.linspace(-20, 20, 3000); k0, sk = 5.0, 0.5
fig, axs = new(0.8, 3.0, 3, 1, sharex=True)
for ax, N in zip(axs, (2, 5, 41)):
    ks = np.linspace(k0 - 2.5 * sk, k0 + 2.5 * sk, N) if N > 2 else np.array([k0 - 0.3, k0 + 0.3])
    w = np.exp(-(ks - k0) ** 2 / (2 * sk**2))
    s = (w[:, None] * np.exp(1j * ks[:, None] * x[None, :])).sum(axis=0); s = s / np.abs(s).max()
    ax.plot(x, s.real, color=BLACK, ls="-", lw=0.6, label=r"$\mathrm{Re}\,\Psi$")
    ax.plot(x, np.abs(s), color=CYAN, ls="-", lw=1.4, label=r"envelope $|\Psi|$"); ax.plot(x, -np.abs(s), color=CYAN, ls="-", lw=1.4)
    ax.set_title(f"sum of {N} plane waves" if N > 2 else "sum of 2 plane waves (beats)"); bare(ax, "bottom"); ax.set(ylim=(-1.1, 1.1), xlim=(-20, 20))
axs[-1].set_xlabel("$x$"); fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=2)
save(fig, f"{out}/FP_buildpacket.png")

# ---------- Gaussian packet: motion and spreading ----------
Lb, N = 160.0, 8192
x = np.linspace(-Lb / 2, Lb / 2, N, endpoint=False); kg = 2 * np.pi * np.fft.fftfreq(N, d=x[1] - x[0])
s0, k0, x0 = 1.0, 3.0, -25.0
phik = np.fft.fft((2 * np.pi * s0**2) ** -0.25 * np.exp(-(x - x0) ** 2 / (4 * s0**2) + 1j * k0 * x))
fig, ax = new(0.85, 1.9)
for k, t in enumerate((0, 5, 10, 15), 1):
    rho = np.abs(np.fft.ifft(phik * np.exp(-1j * kg**2 * t / 2))) ** 2
    ax.fill_between(x, rho, color=COLORS[k - 1], alpha=0.12, lw=0); ax.plot(x, rho, **look(k), label=f"$t={t}$")
    ax.plot(np.sum(x * rho) / np.sum(rho), rho.max() + 0.018, **mark(6, SPECIAL))
arr(ax, (-25, 0.45), (20, 0.45), SPECIAL); ax.text(-2.5, 0.46, "moves with $v=p/m$", color=SPECIAL, ha="center", va="bottom")
ax.set(xlim=(-35, 30), ylim=(0, 0.52), xlabel="$x$", ylabel=r"$|\Psi(x,t)|^2$"); ax.legend(loc="center right", bbox_to_anchor=(1, 0.62))
save(fig, f"{out}/FP_packet_motion.png")

# ---------- narrow and wide packet: position and momentum ----------
xx, kk = np.linspace(-12, 12, 2000), np.linspace(0, 10, 1000)
fig, axs = new(0.9, 2.3, 2, 2)
for row, (s0, name) in enumerate(((0.6, "narrow packet"), (2.5, "wide packet"))):
    env = np.exp(-xx**2 / (4 * s0**2)); a, b = axs[row]
    a.plot(xx, env * np.cos(5 * xx), color=BLACK, ls="-", lw=0.7)
    for s in (1, -1):
        a.plot(xx, s * env, color=CYAN, ls="-", lw=1.4)
    density(b, kk, np.exp(-(kk - 5) ** 2 * 2 * s0**2)); b.set_ylim(0, 1.1); b.set_xlim(0, 10)
    a.set_title(f"{name}: position"); b.set_title(f"{name}: spread of $k$"); bare(a, "bottom"); bare(b, "bottom"); b.set_xticks([5], ["$k_0$"])
axs[1, 0].set_xlabel("$x$"); axs[1, 1].set_xlabel(r"$k=p/\hbar$")
save(fig, f"{out}/FP_uncertainty.png")
