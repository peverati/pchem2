"""Figures for the atomic states section of chapter 9: the 1s2 2s2 2p2 configuration of carbon split into terms and levels
(experimental energies, NIST ASD), its microstates, and the peeling off of the terms.
Usage (from the project root): python3 scripts/make_figures_terms.py img
3P cyan (squares), 1D wine (diamonds), 1S orange (triangles)."""
import sys
from itertools import combinations
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
P3, D1, S1 = 2, 3, 4                                                       # places in the lists of colors and markers

# ---------- configuration, terms, levels ----------
E = {"3P0": 0.0, "3P1": 16.4, "3P2": 43.4, "1D2": 10192.6, "1S0": 21648.0}  # cm^-1
avg3P = (E["3P0"] + 3 * E["3P1"] + 5 * E["3P2"]) / 9; conf = (9 * avg3P + 5 * E["1D2"] + E["1S0"]) / 15
fig, ax = new(1.0, 3.0); link = dict(color=REF, ls=":", lw=0.7)
level(ax, conf, 0.2, 2.0); ax.text(1.1, conf + 350, "$1s^2\\,2s^2\\,2p^2$", ha="center", va="bottom"); ax.text(1.1, conf - 450, "configuration\n(15 microstates)", ha="center", va="top", fontsize=8)
for lab, e, k, deg in [("$^3P$", avg3P, P3, 9), ("$^1D$", E["1D2"], D1, 5), ("$^1S$", E["1S0"], S1, 1)]:
    level(ax, e, 4.0, 5.8, COLORS[k - 1]); ax.plot([2.0, 4.0], [conf, e], **link); ax.plot([5.8, 7.4], [e, e], **link)
    ax.text(4.9, e + 300, f"{lab} ({deg} state{'s' if deg > 1 else ''})", ha="center", va="bottom", color=COLORS[k - 1])
for lab, key, k in (("$^1D_2$", "1D2", D1), ("$^1S_0$", "1S0", S1)):
    level(ax, E[key], 7.4, 9.2, COLORS[k - 1]); ax.text(9.35, E[key], f"{lab}  {E[key]:,.0f} cm$^{{-1}}$", va="center", color=COLORS[k - 1])
level(ax, avg3P, 7.4, 9.2, tint(CYAN, 0.45), 2.6)
for x, a, b in ((1.1, "orbitals only", "(average repulsion)"), (4.9, "terms", "(Coulomb and exchange)"), (8.7, "levels", "(spin–orbit coupling)")):
    ax.text(x, -1300, f"{a}\n{b}", ha="center", va="top", fontsize=8, style="italic")
ax.set(xlim=(-0.75, 12.6), ylim=(-4000, 23800), xticks=[], yticks=range(0, 20001, 5000), ylabel=r"$E/\mathrm{cm}^{-1}$"); ax.spines["bottom"].set_visible(False)
axi = ax.inset_axes([0.755, 0.145, 0.245, 0.24])
for J in range(3):
    e = E[f"3P{J}"]; level(axi, e, 0, 1, CYAN); axi.text(1.12, e, f"$^3P_{J}$  {e:.1f} cm$^{{-1}}$", va="center", fontsize=7.5, color=CYAN)
axi.set(xlim=(-0.1, 4.6), ylim=(-8, 53), xticks=[], yticks=[]); axi.set_title("$^3P$, magnified", fontsize=8, pad=2); axi.spines[["top", "right"]].set_visible(True)
ax.plot([9.2, 9.33], [avg3P, avg3P], **link)
save(fig, f"{out}/Carbon_terms.png")

# ---------- microstates of p2, sorted by ML and MS ----------
micro = list(combinations([(ml, ms) for ml in (1, 0, -1) for ms in (0.5, -0.5)], 2)); cells = {}
for a, b in micro:
    cells.setdefault((a[0] + b[0], int(a[1] + b[1])), []).append((a, b))
one = lambda so: (f"{so[0]:+d}".replace("+0", "0").replace("-", "−")) + (r"$\uparrow$" if so[1] > 0 else r"$\downarrow$")
MLs, MSs = [2, 1, 0, -1, -2], [1, 0, -1]
W = 1.75
fig, ax = new(0.75, 2.85); canvas(ax, (-1.15, 3 * W + 0.03), (-4.03, 1.4))
for i, ML in enumerate(MLs):
    ax.text(-0.12, -i + 0.5, f"$M_L={ML:+d}$".replace("+0", "0"), ha="right", va="center")
    for j, MS in enumerate(MSs):
        ax.add_patch(Rectangle((j * W, -i), W, 1, fc="white", ec=INK, lw=0.6)); lst = cells.get((ML, MS), [])
        for k, (a, b) in enumerate(lst):
            ax.text(j * W + W / 2, -i + 0.5 + 0.29 * ((len(lst) - 1) / 2 - k), f"({one(a)}, {one(b)})", ha="center", va="center", fontsize=8.5)
        if not lst:
            ax.text(j * W + W / 2, -i + 0.5, "–", ha="center", va="center", color=REF)
for j, MS in enumerate(MSs):
    ax.text(j * W + W / 2, 1.2, f"$M_S={MS:+d}$".replace("+0", "0"), ha="center", va="center")
save(fig, f"{out}/Carbon_microstates.png")

# ---------- peeling off the terms ----------
steps = [(D1, [(ML, 0) for ML in MLs]), (P3, [(ML, MS) for ML in (1, 0, -1) for MS in MSs]), (S1, [(0, 0)])]
titles = ["(a) all 15\nmicrostates", "(b) remove $^1D$:\n$L=2$, $S=0$", "(c) remove $^3P$:\n$L=1$, $S=1$", "(d) remove $^1S$:\n$L=0$, $S=0$"]
removed = {(ML, MS): [] for ML in MLs for MS in MSs}
fig, axs = new(1.0, 2.1, 1, 4)
for p, ax in enumerate(axs):
    canvas(ax, (-0.75, 3.05), (-4.05, 1.4)); ax.set_title(titles[p], fontsize=8.5, linespacing=1.05)
    if p:
        k_new, block = steps[p - 1]
        for key in block:
            removed[key].append(k_new)
    for i, ML in enumerate(MLs):
        ax.text(-0.12, -i + 0.5, f"{ML:+d}".replace("+0", "0").replace("-", "−"), ha="right", va="center", fontsize=8)
        for j, MS in enumerate(MSs):
            ax.add_patch(Rectangle((j, -i), 1, 1, fc="white", ec="#888888", lw=0.5)); n, ks = len(cells.get((ML, MS), [])), removed[(ML, MS)]
            for q in range(n):
                x = j + 0.5 + (q - (n - 1) / 2) * 0.3
                if q < len(ks):
                    new_one = p and ks[q] == k_new; c = COLORS[ks[q] - 1]
                    ax.plot(x, -i + 0.5, **mark(ks[q], c if new_one else tint(c, 0.3)))
                else:
                    ax.plot(x, -i + 0.5, **mark(1, "#8C8C8C"))
    for j, MS in enumerate(MSs):
        ax.text(j + 0.5, 1.22, f"{MS:+d}".replace("+0", "0").replace("-", "−"), ha="center", va="center", fontsize=8)
    ax.text(-0.42, 1.24, r"$M_L\backslash M_S$", ha="center", va="center", fontsize=7)
    if p:
        js = [MSs.index(MS) for _, MS in block]; rows = [MLs.index(ML) for ML, _ in block]
        ax.add_patch(Rectangle((min(js) + 0.03, -max(rows) + 0.04), max(js) - min(js) + 0.94, max(rows) - min(rows) + 0.92, fill=False, ec=COLORS[k_new - 1], lw=1.5, zorder=4))
save(fig, f"{out}/Carbon_peeloff.png")
print("microstates:", len(micro))
