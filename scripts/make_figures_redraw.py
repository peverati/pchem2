"""Vector model of the angular momentum, rotational and rovibrational levels, Franck-Condon principle.
Usage (from the project root): python3 scripts/make_figures_redraw.py img"""
import sys
from scipy.linalg import eigh_tridiagonal
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"

# ---------- vector model, l = 2 ----------
l, Lmag, phi = 2, np.sqrt(6), np.linspace(0, 2 * np.pi, 90)
fig = plt.figure(figsize=(0.65 * TEXTWIDTH, 2.75)); fig.set_layout_engine("none"); ax = fig.add_axes([0.06, -0.25, 1.2, 1.38], projection="3d", computed_zorder=False)
for k, m in enumerate(range(2, -3, -1), 1):
    col, rho = COLORS[k - 1], np.sqrt(Lmag**2 - m**2); P, T = np.meshgrid(phi, np.linspace(0, 1, 15))
    if m:
        ax.plot_surface(T * rho * np.cos(P), T * rho * np.sin(P), T * m, color=col, alpha=0.10, lw=0)
    ax.plot(rho * np.cos(phi), rho * np.sin(phi), m + 0 * phi, color=col, ls=LINES[k - 1], lw=1)
    ax.quiver(0, 0, 0, rho * np.cos(0.7), rho * np.sin(0.7), m, color=col, lw=1.4, arrow_length_ratio=0.08, linestyle="-")
    sg = {2: "+2", 1: "+", 0: "", -1: "-", -2: "-2"}[m]
    fig.text(0.01, 0.455 + 0.14 * m, f"$m_\\ell={m:+d}$\n$L_z={sg}\\hbar$" if m else "$m_\\ell=0$\n$L_z=0$", color=col, va="center", fontsize=8.5, linespacing=1.0)
ax.plot([0, 0], [0, 0], [-2.8, 2.8], color=BLACK, ls="-", lw=0.7); ax.text(0, 0, 2.9, "$z$", ha="center")
fig.text(0.01, 0.96, r"$\ell=2$: length of each vector $|\mathbf{L}|=\sqrt{6}\,\hbar\approx2.45\,\hbar$", va="center", fontsize=8.5)
ax.set(xlim=(-2.5, 2.5), ylim=(-2.5, 2.5), zlim=(-3, 3)); ax.set_box_aspect((1, 1, 1.2)); ax.view_init(elev=12, azim=-55); ax.set_axis_off()
save(fig, f"{out}/L_vector_model.png")

# ---------- rotational levels and spectrum ----------
Jmax = 6
fig, (ax, ax2) = new(0.7, 3.4, 2, 1, height_ratios=[1, 0.2])
canvas(ax, (-1.6, 15.2), (-1.5, 46))
for J in range(Jmax + 1):
    E = J * (J + 1); level(ax, E, 0, 13, lw=0.9); ax.text(13.3, E, f"$J={J}$", va="center", fontsize=8); ax.text(-0.3, E, f"${E}B$" if J else "0", va="center", ha="right", fontsize=8)
for J in range(Jmax):
    x = 1.2 + 1.9 * J; arr(ax, (x, J * (J + 1)), (x, (J + 1) * (J + 2)), WINE, 1.2, 7)
    ax.text(x + (0.2 if J else 0.7), (J + 1) * (J + 2) - 1.4 if J else 2.3, f"${J}\\rightarrow{J+1}$", fontsize=7.5, color=WINE, va="top" if J else "bottom", ha="left" if J else "right")
ax.text(-1.6, 46, "$E$", va="top")
pos = [2 * (J + 1) for J in range(Jmax)]; ax2.vlines(pos, 0, 1, color=WINE, lw=1.6); bare(ax2, "bottom"); ax2.set(xlim=(0, 14), ylim=(0, 1.15), xticks=range(0, 15, 2), xticklabels=["0"] + [f"${k}B$" for k in range(2, 15, 2)], xlabel=r"$\tilde{\nu}$")
arr(ax2, (2, 0.5), (4, 0.5), lw=0.7, size=6, style="<|-|>"); ax2.text(3, 0.58, "$2B$", ha="center", va="bottom", fontsize=8)
save(fig, f"{out}/Rot_levels.png")

# ---------- rovibrational transitions ----------
gap = 40.0
fig, ax = new(0.7, 2.9); canvas(ax, (-2.3, 17.9), (-6.5, gap + 23))
for v, base in ((0, 0.0), (1, gap)):
    for J in range(5):
        level(ax, base + J * (J + 1), 0, 16, lw=0.8)
        ax.text(16.3, base + J * (J + 1) + (-0.9 if J == 0 else 0.5 if J == 1 else 0), f"$J={J}$", va="center", fontsize=7.5)
    ax.text(-0.5, base + 8, f"$v={v}$", ha="right", va="center")
for k, J in enumerate(range(4)):
    x = 9.2 + 1.7 * k; top = gap + (J + 1) * (J + 2); arr(ax, (x, J * (J + 1)), (x, top), WINE, 1.1, 7); ax.text(x, top + 0.9, f"R({J})", ha="center", fontsize=7.5, color=WINE)
for k, J in enumerate(range(1, 5)):
    x = 1.3 + 1.7 * k; top = gap + (J - 1) * J; arr(ax, (x, J * (J + 1)), (x, top), CYAN, 1.1, 7); ax.text(x, top + (2.4 if J == 1 else 0.9), f"P({J})", ha="center", fontsize=7.5, color=CYAN)
ax.text(3.8, -4.5, r"P-branch, $\Delta J=-1$", color=CYAN, ha="center", va="center"); ax.text(11.9, -4.5, r"R-branch, $\Delta J=+1$", color=WINE, ha="center", va="center")
save(fig, f"{out}/Rovib_levels.png")

# ---------- Franck-Condon principle ----------
morse = lambda r, De, a, re: De * (1 - np.exp(-a * (r - re))) ** 2
r = np.linspace(0.6, 4.5, 2500); dr, mu = r[1] - r[0], 20.0


def levels(V, n):
    E, W = eigh_tridiagonal(1 / (mu * dr**2) + V, -0.5 / (mu * dr**2) * np.ones(len(r) - 1), select="i", select_range=(0, n - 1)); return E, W / np.sqrt(dr)


V0, V1 = morse(r, 12.0, 1.4, 1.4), morse(r, 10.0, 1.0, 1.9) + 12.0
E0, W0 = levels(V0, 3); E1, W1 = levels(V1, 9); fc = (W0[:, 0] @ W1 * dr) ** 2; vb = int(np.argmax(fc))
fig, ax = new(0.7, 3.0)
ax.plot(r, V0, color=BLACK, ls="-", lw=1.3); ax.plot(r, V1, color=CYAN, ls="-", lw=1.3)
for E, w, col, V in [(E0[0], W0[:, 0], BLACK, V0)] + [(E1[i], W1[:, i], CYAN, V1) for i in range(9)]:
    ins = V <= E + 0.4; ax.plot([r[ins][0], r[ins][-1]], [E, E], color=tint(col, 0.5), ls="-", lw=0.6); ax.plot(r[ins], E + 0.3 * np.sign(w[np.argmax(abs(w))]) * w[ins], color=col, ls="-", lw=0.7)
ax.axvline(1.4, color=REF, ls=":", lw=0.7); arr(ax, (1.4, E0[0]), (1.4, E1[vb]), SPECIAL, 1.6, 10); ax.text(1.47, 8.2, "vertical\ntransition", color=SPECIAL, va="center")
ax.text(4.45, 9.3, "ground state", ha="right"); ax.text(4.45, 20.9, "excited state", color=CYAN, ha="right"); ax.text(1.75, E0[0], "$v''=0$", va="center"); ax.text(r[V1 <= E1[vb]][-1] + 0.35, E1[vb], f"$v'={vb}$", va="center", color=CYAN)
ax.set(xlim=(0.6, 4.5), ylim=(-0.5, 22), xlabel="$R$", ylabel="$E$", xticks=[], yticks=[])
save(fig, f"{out}/Franck_Condon.png")
print("FC factors from v''=0:", np.round(fc, 3), "strongest v' =", vb)
