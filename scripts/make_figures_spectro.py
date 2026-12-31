"""Figures for heteronuclear diatomics (chapter 11) and for spectroscopy (chapter 13): transition dipole, normal modes,
Jablonski diagram, NMR and ESR. Usage (from the project root): python3 scripts/make_figures_spectro.py img"""
import sys
from math import factorial, pi
from matplotlib.patches import Circle
from numpy.polynomial.hermite import hermval
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
trapz = getattr(np, "trapezoid", None) or np.trapz


# ---------- molecular orbitals of HF and CO: bonding cyan, antibonding wine, nonbonding black ----------
def mo_diagram(ax, title, left, right, mos, ylim):
    """left, right: label -> (energy, electrons in each orbital); mos: name -> (energy, electrons, color, links, description)."""
    xl, xr, xm = 0.9, 8.0, 3.3
    for atoms, x0 in ((left, xl), (right, xr)):
        for lab, (e, els) in atoms.items():
            one = len(els) == 1
            for o, n in zip([0] if one else [-0.5, 0, 0.5], els):
                level(ax, e, x0 + o - (0.35 if one else 0.2), x0 + o + (0.35 if one else 0.2)); spins(ax, x0 + o, e, n, 0.22, 2.3) if n else None
            ax.text(x0, e - 1.6, lab, ha="center", va="top", fontsize=8, bbox=dict(fc="white", ec="none", pad=0.2), zorder=2)
    for name, (e, els, col, links, desc) in mos.items():
        one = len(els) == 1; half = 0.35 if one else 0.8
        for o, n in zip([0] if one else [-0.45, 0.45], els):
            level(ax, e, xm + o - 0.35, xm + o + 0.35, col); spins(ax, xm + o, e, n, 0.22, 2.3) if n else None
        ax.text(xm + 0.95, e + 0.3, f"{name} {desc}", va="bottom" if desc.startswith("^") else "center", fontsize=7.5, color=col, bbox=dict(fc="white", ec="none", pad=0.1), zorder=3)
        for side, ea in links:
            a, b = (xl + 0.72, xm - half) if side == "L" else (xr - 0.72, xm + half); ax.plot([a, b], [ea, e], color="#999999", ls=":", lw=0.6, zorder=0)
    ax.set_title(title, fontsize=9); ax.set(xlim=(0, 8.8), ylim=ylim, xticks=[]); ax.spines["bottom"].set_visible(False)


fig, axs = new(1.0, 3.3, 1, 2)
mo_diagram(axs[0], "HF (left: H, right: F)", {"$1s$": (-13.6, [1])}, {"$2s$": (-40.2, [2]), "$2p$": (-18.6, [2, 2, 1])},
           {r"$4\sigma^*$": (-4.0, [0], WINE, [("L", -13.6), ("R", -18.6)], "antibonding"), r"$1\pi$": (-16.0, [2, 2], BLACK, [("R", -18.6)], "lone pairs of F"),
            r"$3\sigma$": (-19.9, [2], CYAN, [("L", -13.6), ("R", -18.6)], "mostly F"), r"$2\sigma$": (-39.0, [2], BLACK, [("R", -40.2)], "nonbonding")}, (-44.5, 0))
mo_diagram(axs[1], "CO (left: C, right: O)", {"$2s$": (-19.4, [2]), "$2p$": (-10.7, [1, 1, 0])}, {"$2s$": (-32.4, [2]), "$2p$": (-15.9, [2, 1, 1])},
           {r"$6\sigma^*$": (-2.0, [0], WINE, [("L", -10.7), ("R", -15.9)], "antibonding"), r"$2\pi^*$": (-7.0, [0, 0], WINE, [("L", -10.7), ("R", -15.9)], "LUMO, mostly C"),
            r"$5\sigma$": (-13.6, [2], BLACK, [("L", -19.4), ("L", -10.7)], "HOMO, mostly C"), r"$1\pi$": (-16.9, [2, 2], CYAN, [("L", -10.7), ("R", -15.9)], "mostly O"),
            r"$4\sigma$": (-20.2, [2], CYAN, [("R", -15.9), ("L", -19.4)], "mostly O"), r"$3\sigma$": (-38.3, [2], CYAN, [("R", -32.4)], "mostly O $2s$")}, (-44.5, 0))
axs[0].set_ylabel(r"$E/\mathrm{eV}$")
save(fig, f"{out}/MO_HF_CO.png")

# ---------- CO: frontier orbitals, schematic (Slater functions with illustrative coefficients) ----------
R, zC, zO = 2.13, 1.57, 2.23; C, O = -R / 2, R / 2
X, Z = np.meshgrid(np.linspace(-3.0, 3.0, 400), np.linspace(-4.0, 4.0, 500))
r = lambda zc: np.sqrt(X**2 + (Z - zc) ** 2); s2 = lambda zc, k: r(zc) * np.exp(-k * r(zc)); pz = lambda zc, k: (Z - zc) * np.exp(-k * r(zc)); px = lambda zc, k: X * np.exp(-k * r(zc))
homo = 0.65 * s2(C, zC) - 0.75 * pz(C, zC) - 0.25 * s2(O, zO) - 0.25 * pz(O, zO); lumo = 0.8 * px(C, zC) - 0.55 * px(O, zO)
fig, axs = new(0.85, 1.7, 1, 2)
for ax, f, t in zip(axs, [homo, lumo], [r"$5\sigma$ (HOMO)", r"$2\pi^*$ (LUMO)"]):
    m = np.abs(f).max(); ax.contourf(Z, X, f, levels=np.linspace(-m, m, 41), cmap=SIGN_MAP); ax.plot([C, O], [0, 0], **mark(1, BLACK))
    for z, lab in ((C, "C"), (O, "O")):
        ax.text(z, -2.75, lab, ha="center", va="bottom", weight="bold")
    ax.set_title(t); ax.set_aspect("equal"); bare(ax, "top", "right", "left", "bottom")
save(fig, f"{out}/CO_frontier.png")

# ---------- transition dipole of the harmonic oscillator ----------
x = np.linspace(-5, 5, 1001)
ho = lambda n: hermval(x, [0] * n + [1]) * np.exp(-(x**2) / 2) / np.sqrt(2**n * factorial(n) * np.sqrt(pi))
fig, axs = new(1.0, 2.1, 1, 2, sharey=True)
for ax, n, t in zip(axs, (1, 2), (r"$v=0\rightarrow 1$: allowed", r"$v=0\rightarrow 2$: forbidden")):
    f = ho(n) * x * ho(0); zero(ax)
    ax.fill_between(x, f, where=f >= 0, color=POS, alpha=0.3, lw=0); ax.fill_between(x, f, where=f <= 0, color=NEG, alpha=0.4, lw=0)
    ax.plot(x, f, **look(1), label=rf"$\psi_{n}\,x\,\psi_0$"); ax.plot(x, ho(0), **look(4), label=r"$\psi_0$"); ax.plot(x, ho(n), **look(5), label=rf"$\psi_{n}$")
    ax.text(-4.9, -0.86, f"integral = {abs(trapz(f, x)):.2f}", color=SPECIAL, va="center"); ax.set(title=t, xlabel="$x$", xlim=(-5, 5), ylim=(-0.98, 1.12), yticks=[-0.5, 0, 0.5, 1]); ax.legend(loc="upper center", ncol=3, columnspacing=0.9, handlelength=2.6, handletextpad=0.4)
save(fig, f"{out}/Transition_dipole.png")


# ---------- normal modes of H2O and CO2 ----------
def atom(ax, xy, r, col, lab):
    ax.add_patch(Circle(xy, r, fc=col, ec=INK, lw=0.8, zorder=3)); ax.text(*xy, lab, ha="center", va="center_baseline", fontsize=8, zorder=6, color=BLACK if col == "white" else "white")


th = np.radians(104.5 / 2); O = np.array([0, 0.25]); H1, H2 = O + np.array([-np.sin(th), -np.cos(th)]), O + np.array([np.sin(th), -np.cos(th)])
u1, u2 = H1 - O, H2 - O; p1, p2 = np.array([u1[1], -u1[0]]), np.array([-u2[1], u2[0]])
Cc, O1, O2 = np.zeros(2), np.array([-1.16, 0]), np.array([1.16, 0]); V = lambda a, b: np.array([a, b], float)
h2o = [("symmetric stretch", 3657, "IR and Raman", [(O, V(0, 0.4)), (H1, 0.5 * u1), (H2, 0.5 * u2)]), ("bend", 1595, "IR and Raman", [(O, V(0, -0.42)), (H1, -0.5 * p1), (H2, -0.5 * p2)]),
       ("antisymmetric stretch", 3756, "IR and Raman", [(O, V(0.42, 0)), (H1, -0.48 * u1), (H2, 0.5 * u2)])]
co2 = [("symmetric stretch", "≈1330", "Raman only", [(O1, V(-0.5, 0)), (O2, V(0.5, 0))]), ("bend (×2)", 667, "IR only", [(Cc, V(0, 0.55)), (O1, V(0, -0.45)), (O2, V(0, -0.45))]),
       ("antisymmetric stretch", 2349, "IR only", [(Cc, V(0.55, 0)), (O1, V(-0.5, 0)), (O2, V(-0.42, 0))])]
fig, axs = new(1.0, 2.75, 2, 3, height_ratios=[1.5, 1])
for row, (mol, modes) in enumerate((("H$_2$O", h2o), ("CO$_2$", co2))):
    for ax, (name, wn, act, vec) in zip(axs[row], modes):
        ends = [(O, H1), (O, H2)] if row == 0 else [(O1, O2)]
        for a, b in ends:
            ax.plot(*zip(a, b), color="#888888", ls="-", lw=2.2, zorder=1)
        for xy, rr, col, lab in ([(O, 0.21, WINE, "O"), (H1, 0.17, "white", "H"), (H2, 0.17, "white", "H")] if row == 0 else [(O1, 0.21, WINE, "O"), (Cc, 0.2, INK, "C"), (O2, 0.21, WINE, "O")]):
            atom(ax, xy, rr, col, lab)
        for xy, d in vec:
            arr(ax, xy + d / np.linalg.norm(d) * 0.2, xy + d, SPECIAL, 1.2, 7, z=5)
        ax.set_title(f"{mol} {name}\n{wn} cm$^{{-1}}$, {act}", fontsize=8, linespacing=1.05); canvas(ax, (-1.8, 1.8), (-1.1, 0.75) if row == 0 else (-0.6, 0.65), equal=True)
save(fig, f"{out}/Normal_modes.png")

# ---------- Jablonski diagram ----------
fig, ax = new(0.9, 3.3); canvas(ax, (-0.6, 11.0), (-0.3, 11.9))
for lab, e, x0, x1 in (("S$_0$", 0.0, 0.6, 10.2), ("S$_1$", 6.0, 0.6, 4.8), ("S$_2$", 9.5, 0.6, 4.8), ("T$_1$", 4.6, 6.4, 10.2)):
    level(ax, e, x0, x1)
    for k in (1, 2, 3):
        ax.plot([x0, x1], [e + 0.35 * k] * 2, color="#999999", ls="-", lw=0.5, zorder=1)
    ax.text(x0 - 0.15 if lab != "T$_1$" else x1 + 0.12, e, lab, ha="right" if lab != "T$_1$" else "left", va="center")
ax.text(2.7, 11.6, "singlets", ha="center", va="center", style="italic"); ax.text(8.3, 11.6, "triplets", ha="center", va="center", style="italic")


def straight(x, y1, y2, col, lab, ls="-"):
    ax.plot([x, x], [y1, y2 + (0.4 if y1 > y2 else -0.4)], color=col, ls=ls, lw=1.6, zorder=4); arr(ax, (x, y2 + (0.45 if y1 > y2 else -0.45)), (x, y2), col, 1.6, 9, z=5)
    ax.text(x + 0.12, 2.9, lab, color=col, fontsize=8, ha="left", va="center", rotation=90)


def wavy(a, b, col):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; n = np.array([-u[1], u[0]]); t = np.linspace(0, max(L - 0.35, 0.1), 200)
    xy = a + np.outer(t, u) + np.outer(0.11 * np.sin(2 * pi * t / 0.42), n); ax.plot(*xy.T, color=col, ls="-", lw=1.0, zorder=4); arr(ax, a + u * t[-1], b, col, 1.0, 7, z=5)


GR = "#666666"
straight(1.0, 0, 7.05, SPECIAL, "absorption"); straight(1.9, 0, 10.2, SPECIAL, "absorption"); straight(3.9, 6.0, 0.7, GREEN, "fluorescence (ns)", LONG); straight(8.3, 4.6, 1.05, WINE, "phosphorescence\n(μs–s)", SHORT)
wavy((2.9, 10.2), (2.9, 9.5), GR); ax.text(4.95, 10.05, "vibrational\nrelaxation", fontsize=8, color=GR, va="center", linespacing=1.0); wavy((2.9, 9.5), (2.9, 7.05), GR); ax.text(3.15, 8.3, "internal\nconversion", fontsize=8, color=GR, va="center", linespacing=1.0)
wavy((2.6, 7.05), (2.6, 6.0), GR); wavy((4.8, 6.0), (6.4, 5.3), ORANGE); ax.text(5.0, 6.75, "intersystem\ncrossing", fontsize=8, color=ORANGE, va="center", linespacing=1.0); wavy((7.2, 5.3), (7.2, 4.6), GR)
arr(ax, (-0.55, 0), (-0.55, 11.7), lw=0.8); ax.text(-0.35, 11.6, "$E$", va="center")
save(fig, f"{out}/Jablonski.png")

# ---------- magnetic resonance ----------
fig, axs = new(1.0, 2.0, 1, 3, width_ratios=[1.15, 1.3, 1.2])
ax = axs[0]; B = np.array([0, 1.0])
ax.plot(B, 0.5 * B, color=CYAN, ls=LONG); ax.plot(B, -0.5 * B, color=WINE, ls="-")
ax.text(0.28, 0.53, r"$m=-\frac{1}{2}$ ($\beta$)", color=CYAN, va="center", ha="center"); ax.text(0.28, -0.53, r"$m=+\frac{1}{2}$ ($\alpha$)", color=WINE, va="center", ha="center")
arr(ax, (0.75, -0.375), (0.75, 0.375), SPECIAL, 1.0, 7, "<|-|>"); ax.text(0.80, 0, r"$h\nu$", color=SPECIAL, va="center")
ax.set(xlabel="$B$", ylabel="$E$", xticks=[0.75], xticklabels=["$B_0$"], yticks=[], xlim=(0, 1.05), ylim=(-0.66, 0.66)); ax.set_title("(a) spin $\\frac{1}{2}$ in a field,\n$\\gamma>0$", linespacing=1.0)
ax = axs[1]; d = np.linspace(0.5, 4.5, 40000); lor = lambda x0, w=0.006: 1 / (1 + ((d - x0) / w) ** 2); J = 7.0 / 400          # 1H NMR of ethanol, 400 MHz, first order, J = 7 Hz
spec = sum(3 * r / 4 * lor(1.18 + k * J) for k, r in zip((-1, 0, 1), (1, 2, 1))) + sum(2 * r / 8 * lor(3.69 + k * J) for k, r in zip((-1.5, -0.5, 0.5, 1.5), (1, 3, 3, 1))) + lor(2.61)
ax.plot(d, spec, color=BLACK, ls="-", lw=0.6)
for x0, lab in ((1.18, "CH$_3$\ntriplet"), (3.69, "CH$_2$\nquartet"), (2.61, "OH")):
    ax.text(x0, spec[abs(d - x0) < 0.06].max() + 0.06, lab, ha="center", va="bottom", fontsize=8, linespacing=1.0)
ax.set(xlim=(4.3, 0.6), ylim=(0, 2.05), yticks=[], xlabel=r"$\delta/\mathrm{ppm}$"); ax.set_title("(b) $^1$H NMR of ethanol\n(simulated)", linespacing=1.0); ax.spines["left"].set_visible(False)
ax = axs[2]; Bf, w = np.linspace(334, 346, 8000), 0.12                      # ESR of the methyl radical: first derivative, a = 2.3 mT
sig = sum(r * (-2 * (Bf - 340 - 2.3 * k) / w**2) / (1 + ((Bf - 340 - 2.3 * k) / w) ** 2) ** 2 for k, r in zip((-1.5, -0.5, 0.5, 1.5), (1, 3, 3, 1)))
ax.plot(Bf, sig / np.abs(sig).max(), color=BLACK, ls="-", lw=0.6); arr(ax, (338.85, -1.15), (341.15, -1.15), SPECIAL, 0.9, 6, "<|-|>"); ax.text(340, -1.22, "$a=2.3$ mT", ha="center", va="top", color=SPECIAL)
ax.set(xlabel=r"$B/\mathrm{mT}$", yticks=[], ylim=(-1.6, 1.1), xlim=(334, 346), xticks=[336, 340, 344]); ax.set_title("(c) ESR of $\\cdot$CH$_3$\n(simulated)", linespacing=1.0); ax.spines["left"].set_visible(False)
save(fig, f"{out}/Magnetic_resonance.png")
