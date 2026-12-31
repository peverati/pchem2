"""Figures for chapter 7: spin (Stern-Gerlach), vector model of spin, parity. Usage (from the project root): python3 scripts/make_figures_ch7.py img"""
import sys
from matplotlib.patches import FancyBboxPatch, Polygon
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
UP, DN = POS, NEG
box = lambda x, y, w, h, **k: FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", **{"ec": INK, "lw": 0.8, **k})

# ---------- Stern-Gerlach apparatus ----------
fig, axs = plt.subplots(1, 3, figsize=(TEXTWIDTH, 1.75), width_ratios=[6.2, 1.05, 1.9])
ax = canvas(axs[0], (0, 10), (-3.3, 2.9))
ax.add_patch(box(0.15, -0.7, 1.3, 1.4, fc=tint(ORANGE, 0.35))); ax.text(0.85, -1.0, "oven\n(Ag)", ha="center", va="top", fontsize=8)
for xs in (2.0, 2.6):
    for y in (0.14, -1.14):
        ax.add_patch(Rectangle((xs, y), 0.1, 1.0, color=INK, lw=0))
ax.add_patch(Polygon([[3.6, 2.4], [6.4, 2.4], [6.4, 1.3], [5.0, 0.6], [3.6, 1.3]], fc=STEEL, ec=INK, lw=0.8)); ax.add_patch(Rectangle((3.6, -2.4), 2.8, 1.5, fc=STEEL, ec=INK, lw=0.8))
ax.text(5.0, 1.75, "N", ha="center", va="center", weight="bold"); ax.text(5.0, -1.65, "S", ha="center", va="center", weight="bold")
ax.text(5.0, -2.6, "inhomogeneous\nmagnet", ha="center", va="top", fontsize=8, linespacing=0.95)
ax.plot([1.5, 3.6], [0, 0], color=INK, ls="-", lw=1.4); xs = np.linspace(3.6, 8.6, 100)
ax.plot(xs, 0.06 * (xs - 3.6) ** 2, color=UP, ls="-", lw=1.4); ax.plot(xs, -0.06 * (xs - 3.6) ** 2, color=DN, ls=LONG, lw=1.4)
ax.add_patch(Rectangle((8.6, -2.2), 0.18, 4.4, fc=REGION, ec=INK, lw=0.6)); ax.text(8.69, -2.6, "screen", ha="center", va="top", fontsize=8)
arr(ax, (9.35, -1.0), (9.35, 1.0), lw=0.8, size=7); ax.text(9.5, 0, "$z$", va="center")
Y, X = np.meshgrid(np.linspace(-1, 1, 400), np.linspace(-1, 1, 120), indexing="ij")
smear = np.exp(-(X**2) / 0.08) * (np.abs(Y) < 0.75)
spots = sum(np.exp(-((Y - s) ** 2 / 0.012 + X**2 / 0.08)) for s in (0.6, -0.6))
for ax, img, title in ((axs[1], smear, "classical\nprediction"), (axs[2], spots, "observed")):
    ax.imshow(img, extent=[-1, 1, -1, 1], cmap="gray", vmin=0, vmax=1, aspect="auto", origin="lower"); ax.set_title(title, fontsize=8); bare(ax)
ax.set_xlim(-1, 2.6)
ax.text(1.12, 0.6, r"$m_s=+\frac{1}{2}$", color=UP, va="center"); ax.text(1.12, -0.6, r"$m_s=-\frac{1}{2}$", color=DN, va="center"); ax.set_title("observed", fontsize=8, x=0.28)
save(fig, f"{out}/SG_apparatus.png")


# ---------- sequential Stern-Gerlach experiments ----------
def sg(ax, x, y, label):
    ax.add_patch(box(x, y - 0.45, 1.3, 0.9, fc="#EEEEEE")); ax.text(x + 0.65, y, label, ha="center", va="center")


def beam(ax, a, b, col, txt=None, pos=None):
    arr(ax, a, b, col, 1.3, 8)
    if txt:
        ax.text(*(pos or ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.12)), txt, ha="center", va="bottom", fontsize=8.5, color=col)


def blocked(ax, x, y, col, txt):
    ax.plot([x, x + 0.6], [y, y], color=col, ls="-", lw=1.3); ax.plot([x + 0.65] * 2, [y - 0.22, y + 0.22], color=col, ls="-", lw=2.2)
    ax.text(x + 0.85, y, txt, fontsize=8, color=col, va="center")


fig, axs = new(1.0, 3.3, 3, 1)
for ax, lab in zip(axs, "abc"):
    canvas(ax, (-0.3, 13.6), (-1.2, 1.45)); ax.text(-0.3, 1.4, f"({lab})", weight="bold", fontsize=10, va="top")
    beam(ax, (0, 0), (1.4, 0), INK, "$N$"); sg(ax, 1.5, 0, r"SG$_z$")
ax = axs[0]
beam(ax, (2.95, 0.2), (4.6, 0.75), UP); ax.text(4.75, 0.75, r"$N/2$  $\uparrow_z$", color=UP, va="center"); beam(ax, (2.95, -0.2), (4.6, -0.75), DN); ax.text(4.75, -0.75, r"$N/2$  $\downarrow_z$", color=DN, va="center")
for ax, lab in ((axs[1], r"SG$_z$"), (axs[2], r"SG$_x$")):
    beam(ax, (2.95, 0.2), (5.1, 0.2), UP, r"$N/2$  $\uparrow_z$"); blocked(ax, 2.95, -0.45, DN, r"$\downarrow_z$ blocked"); sg(ax, 5.55, 0.2, lab)
ax = axs[1]; beam(ax, (7.0, 0.35), (8.6, 0.85), UP); ax.text(8.75, 0.85, r"$N/2$  $\uparrow_z$", color=UP, va="center"); ax.text(8.75, -0.1, "no change: the state\nwas already $\\uparrow_z$", fontsize=8.5, va="center")
ax = axs[2]; beam(ax, (7.0, 0.4), (9.1, 0.4), GREEN, r"$N/4$  $\rightarrow_x$"); blocked(ax, 7.0, -0.3, ORANGE, r"$\leftarrow_x$ blocked"); sg(ax, 9.6, 0.4, r"SG$_z$")
beam(ax, (11.05, 0.6), (12.1, 1.0), UP); ax.text(12.2, 1.0, r"$N/8$  $\uparrow_z$", color=UP, va="center"); beam(ax, (11.05, 0.2), (12.1, -0.2), DN); ax.text(12.2, -0.2, r"$N/8$  $\downarrow_z$", color=DN, va="center")
save(fig, f"{out}/SG_sequential.png")

# ---------- spin vector cones ----------
fig = plt.figure(figsize=(0.6 * TEXTWIDTH, 2.5)); fig.set_layout_engine("none"); ax = fig.add_axes([-0.12, -0.2, 1.3, 1.3], projection="3d", computed_zorder=False)
S, phi = np.sqrt(3) / 2, np.linspace(0, 2 * np.pi, 80)
for a in ([-0.9, 0.9], [0, 0]), ([0, 0], [-0.9, 0.9]):
    ax.plot(*a, [0, 0], color=REF, ls=":", lw=0.7)
ax.text(0.98, 0, 0, "$x$"); ax.text(0, 0.98, 0, "$y$")
for mz, col, ls in ((0.5, UP, "-"), (-0.5, DN, LONG)):
    rho = np.sqrt(S**2 - mz**2); P, T = np.meshgrid(phi, np.linspace(0, 1, 20))
    ax.plot_surface(T * rho * np.cos(P), T * rho * np.sin(P), T * mz, color=col, alpha=0.15, lw=0)
    ax.plot(rho * np.cos(phi), rho * np.sin(phi), mz + 0 * phi, color=col, ls=ls, lw=1)
    for p0 in (0.6, 2.4, 4.3):
        ax.quiver(0, 0, 0, rho * np.cos(p0), rho * np.sin(p0), mz, color=col, lw=1.4 if p0 == 0.6 else 1.0, arrow_length_ratio=0.1, alpha=1 if p0 == 0.6 else 0.35, linestyle="-")
    ax.plot([0, 0], [0, 0], [0, mz], color=col, ls="-", lw=2)
    y = 0.80 if mz > 0 else 0.13
    fig.text(0.02, y, r"$S_z=+\hbar/2$" if mz > 0 else r"$S_z=-\hbar/2$", color=col, va="center"); fig.text(0.98, y, r"$\alpha$: $m_s=+\frac{1}{2}$" if mz > 0 else r"$\beta$: $m_s=-\frac{1}{2}$", color=col, va="center", ha="right")
ax.plot([0, 0], [0, 0], [-0.95, 0.95], color=BLACK, ls="-", lw=0.7); ax.text(0, 0, 1.0, "$z$", ha="center")
fig.text(0.02, 0.95, r"length of each vector: $|\mathbf{S}|=\frac{\sqrt{3}}{2}\hbar$", va="center")
ax.set(xlim=(-0.9, 0.9), ylim=(-0.9, 0.9), zlim=(-1, 1)); ax.set_box_aspect((1, 1, 1.1)); ax.view_init(elev=14, azim=-60); ax.set_axis_off()
save(fig, f"{out}/Spin_cones.png")

# ---------- parity of particle-in-a-box states ----------
x = np.linspace(-0.5, 0.5, 500)
fig, ax = new(0.65, 2.9)
for n in range(1, 5):
    psi = np.sqrt(2) * (np.cos(n * np.pi * x) if n % 2 else np.sin(n * np.pi * x)); even = n % 2
    ax.plot([-0.5, 0.5], [n**2] * 2, color=REF, ls=":", lw=0.7); ax.plot(x, n**2 + 0.9 * psi, **look(1))
    ax.text(0.54, n**2, f"$n={n}$: " + (r"even, $\Pi=+1$" if even else r"odd, $\Pi=-1$"), va="center", color=UP if even else DN)
ax.plot([0, 0], [0, 17.8], **look(6)); ax.text(0, 18.0, r"$x\rightarrow -x$", color=SPECIAL, ha="center", va="bottom")
for s in (-0.5, 0.5):
    ax.plot([s, s], [0, 18], color=BLACK, ls="-", lw=1.6)
ax.set(xticks=[-0.5, 0, 0.5], xticklabels=["$-a/2$", "0", "$+a/2$"], yticks=[], ylabel="$E$", xlabel="$x$", xlim=(-0.55, 0.52), ylim=(0, 19.3)); ax.spines["bottom"].set_bounds(-0.5, 0.5); ax.spines["left"].set_visible(False)
save(fig, f"{out}/PIB_parity.png")
