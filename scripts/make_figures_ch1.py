"""Figures for the classical waves section of chapter 1. Usage (from the project root): python3 scripts/make_figures_ch1.py img"""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"

# ---------- traveling wave ----------
lam, k = 2.0, np.pi
x = np.linspace(0, 6, 800)
fig, ax = new(0.75, 1.9)
ax.plot(x, np.sin(k * x), **look(1), label="$t=0$")
ax.plot(x, np.sin(k * (x - 0.4)), **look(2), label="a short time later")
zero(ax)
arr(ax, (0.5, 1.2), (2.5, 1.2), SPECIAL, style="<|-|>", lw=0.9, size=7); ax.text(1.5, 1.27, r"wavelength $\lambda$", ha="center", va="bottom", color=SPECIAL)
arr(ax, (4.5, 0), (4.5, 1), SPECIAL, style="<|-|>", lw=0.9, size=7); ax.text(4.62, 1.27, r"amplitude $A$", color=SPECIAL, ha="center", va="bottom")
arr(ax, (4.9, -1.4), (5.95, -1.4)); ax.text(4.8, -1.4, "speed $v$", ha="right", va="center")
ax.set(xlabel="$x$", ylabel="$y(x,t)$", xlim=(0, 6), ylim=(-1.6, 1.75), xticks=[], yticks=[-1, 0, 1], yticklabels=["$-A$", "0", "$A$"])
ax.legend(loc="lower left", ncol=2, bbox_to_anchor=(-0.02, -0.03), columnspacing=1.2)
save(fig, f"{out}/Wave_traveling.png")

# ---------- standing waves on a string ----------
x = np.linspace(0, 1, 600)
fig, ax = new(0.6, 2.9)
for n in range(1, 5):
    base, psi = 2.6 * (n - 1), np.sin(n * np.pi * x)
    for f in (-0.5, 0.5):
        ax.plot(x, base + f * psi, color="#BBBBBB", ls="-", lw=0.6)
    ax.plot(x, base + psi, **look(1)); ax.plot(x, base - psi, **look(2))
    ax.plot([0, 1], [base, base], color=REF, ls=":", lw=0.7)
    ax.plot([j / n for j in range(1, n)], [base] * (n - 1), clip_on=False, **point())
    ax.plot([0, 1], [base, base], clip_on=False, **mark(2, BLACK))
    ax.text(1.06, base, f"$n={n}$,  $\\lambda_{n}=" + {1: "2L", 2: "L", 3: "2L/3", 4: "L/2"}[n] + "$", va="center")
ax.set(xlim=(0, 1), ylim=(-1.2, 9.0), xticks=[0, 1], xticklabels=["0", "$L$"], yticks=[], xlabel="$x$"); ax.spines["left"].set_visible(False)
save(fig, f"{out}/Wave_standing.png")

# ---------- interference ----------
x = np.linspace(0, 4, 800)
fig, axs = new(1.0, 1.75, 1, 2, sharey=True)
for ax, ph, title in ((axs[0], 0, "constructive (in phase)"), (axs[1], np.pi, "destructive (out of phase)")):
    w1, w2 = np.sin(2 * np.pi * x), np.sin(2 * np.pi * x + ph)
    zero(ax)
    ax.plot(x, w1 + w2, **look(1), label="sum")
    ax.plot(x, w1, **look(2), label="wave 1"); ax.plot(x, w2, **look(3), label="wave 2")
    ax.set(title=title, xticks=[], yticks=[], xlabel="$x$", xlim=(0, 4), ylim=(-2.2, 2.2))
axs[0].set_ylabel("$y$")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=3)
save(fig, f"{out}/Wave_interference.png")
