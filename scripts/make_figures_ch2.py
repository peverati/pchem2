"""Figures for chapter 2: black-body radiation, photoelectric effect, hydrogen spectrum.
Usage (from the project root): python3 scripts/make_figures_ch2.py img
The visible spectrum keeps its real colors."""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
h, c, kB = 6.62607e-34, 2.99792e8, 1.380649e-23


def wl_to_rgb(wl):
    """Approximate RGB color of a visible wavelength in nm."""
    if 380 <= wl < 440: r, g, b = -(wl - 440) / 60, 0, 1
    elif wl < 490: r, g, b = 0, (wl - 440) / 50, 1
    elif wl < 510: r, g, b = 0, 1, -(wl - 510) / 20
    elif wl < 580: r, g, b = (wl - 510) / 70, 1, 0
    elif wl < 645: r, g, b = 1, -(wl - 645) / 65, 0
    elif wl <= 780: r, g, b = 1, 0, 0
    else: r, g, b = 0, 0, 0
    f = 0.3 + 0.7 * (wl - 380) / 40 if wl < 420 else (0.3 + 0.7 * (780 - wl) / 80 if wl > 700 else 1)
    return (r * f, g * f, b * f)


def visible(ax, edges, to_nm):
    """Visible band in its real colors."""
    for lo, hi in zip(edges[:-1], edges[1:]):
        ax.axvspan(lo, hi, color=tint(wl_to_rgb(to_nm((lo + hi) / 2)), 0.25), lw=0, zorder=-1)


# ---------- black body ----------
lam = np.linspace(50e-9, 3000e-9, 1500)
planck = lambda l, T: 2 * h * c**2 / l**5 / np.expm1(h * c / (l * kB * T)) * 1e-12      # kW m^-2 sr^-1 nm^-1
rj = lambda l, T: 2 * c * kB * T / l**4 * 1e-12
fig, ax = new(0.8, 2.3)
visible(ax, np.linspace(380, 750, 120), lambda v: v)
for k, T in enumerate((5800, 4500, 3000), 1):
    ax.plot(lam * 1e9, planck(lam, T), **look(k), label=f"Planck, {T} K")
    lmax = 2.898e-3 / T; ax.plot(lmax * 1e9, planck(lmax, T), **point())
ax.plot(lam * 1e9, rj(lam, 5800), **look(4), label="Rayleigh–Jeans, 5800 K")
ax.text(565, 32.5, "visible", ha="center", va="top", fontsize=8)
ax.set(xlabel=r"$\lambda/\mathrm{nm}$", ylabel=r"$I/(\mathrm{kW\,m^{-2}\,sr^{-1}\,nm^{-1}})$", xlim=(0, 3000), ylim=(0, 33))
ax.legend(loc="upper right")
save(fig, f"{out}/Blackbody.png")

# ---------- photoelectric effect ----------
heV = 4.135668e-15
fig, ax = new(0.8, 2.3)
visible(ax, np.linspace(4.0, 7.9, 120), lambda f: c / (f * 1e14) * 1e9)
for k, (name, phi) in enumerate((("cesium", 2.1), ("sodium", 2.3), ("zinc", 4.3)), 1):
    nn = np.array([phi / heV, 1.6e15])
    ax.plot(nn / 1e14, heV * nn - phi, **look(k), label=f"{name}, $\\phi={phi}$ eV"); ax.plot(phi / heV / 1e14, 0, clip_on=False, **point())
ax.text(5.95, 3.95, "visible", ha="center", va="top", fontsize=8)
ax.annotate("slope $=h$", xy=(13.0, heV * 13e14 - 4.3), xytext=(13.7, 0.45), va="center", arrowprops=arrow(lw=0.7, size=7))
ax.set(xlabel=r"$\nu/10^{14}\,\mathrm{Hz}$", ylabel=r"$K_{\mathrm{max}}/\mathrm{eV}$", xlim=(0, 16), ylim=(0, 4))
ax.legend(loc="upper left", bbox_to_anchor=(-0.01, 0.9), handlelength=2.2)
save(fig, f"{out}/Photoelectric.png")

# ---------- hydrogen spectrum ----------
fig, (ax, ax2) = new(0.85, 3.5, 2, 1, height_ratios=[1, 0.1])
E = lambda n: -13.6057 / n**2
wave = lambda lo, up: 1 / (1.09678e7 * (1 / lo**2 - 1 / up**2)) * 1e9
for n in range(1, 8):
    level(ax, E(n), 0, 10, lw=0.9)
    if n <= 4:
        ax.text(10.15, E(n), f"$n={n}$", va="center", fontsize=8)
ax.plot([0, 10], [0, 0], color=REF, ls=":", lw=0.8); ax.text(10.15, 0.12, r"$n=5,6,\ldots,\infty$", va="center", fontsize=8)
for name, lo, x0 in [("Lyman (UV)", 1, 0.6), ("Balmer (visible)", 2, 4.0), ("Paschen (IR)", 3, 7.6)]:
    for j, up in enumerate(range(lo + 1, lo + 6)):
        w = wave(lo, up)
        arr(ax, (x0 + 0.45 * j, E(up)), (x0 + 0.45 * j, E(lo)), wl_to_rgb(w) if 380 <= w <= 700 else "#777777", 1.2, 7)
    ax.text(x0 + 0.9, E(lo) - 0.35, name, ha="center", va="top", fontsize=8)
ax.set(xlim=(0, 10), ylim=(-14.7, 0.6), xticks=[], ylabel=r"$E/\mathrm{eV}$"); ax.spines["bottom"].set_visible(False)
ax2.set_facecolor("black"); bare(ax2)
for up in range(3, 8):
    w = wave(2, up); ax2.axvline(w, color=wl_to_rgb(w), ls="-", lw=1.5)
    ax2.text(w, 1.1, f"{w:.0f}", ha="center" if up != 7 else "right", va="bottom", fontsize=7.5, transform=ax2.get_xaxis_transform())
ax2.set(xlim=(380, 700), xticks=[400, 500, 600, 700], xlabel=r"Balmer lines, $\lambda/\mathrm{nm}$")
save(fig, f"{out}/H_spectrum.png")
