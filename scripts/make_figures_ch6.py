"""Figure for chapter 6: superposition of two states of the particle in a box.
Usage (from the project root): python3 scripts/make_figures_ch6.py img"""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
trapz = getattr(np, "trapezoid", None) or np.trapz
x = np.linspace(0, 1, 600)
p1, p2 = np.sqrt(2) * np.sin(np.pi * x), np.sqrt(2) * np.sin(2 * np.pi * x)
rho = lambda t: np.abs(p1 * np.exp(-2j * np.pi * t / 3) + p2 * np.exp(-8j * np.pi * t / 3)) ** 2 / 2      # t in periods; E2 - E1 = 3, E1 = 1
fig, axd = plt.subplot_mosaic("abcd;eeee", figsize=(TEXTWIDTH, 2.7))
for key, t, lab in zip("abcd", (0, 0.25, 0.5, 0.75), ("$t=0$", "$t=T/4$", "$t=T/2$", "$t=3T/4$")):
    ax = axd[key]; density(ax, x, rho(t)); ax.axvline(trapz(x * rho(t), x), **look(6))
    ax.set(title=lab, xticks=[0, 0.5, 1], xticklabels=["0", "$a/2$", "$a$"], yticks=[], ylim=(0, 3.7), xlim=(0, 1), xlabel="$x$")
axd["a"].set_ylabel(r"$|\Psi(x,t)|^2$")
tt = np.linspace(0, 2, 400); xm = [trapz(x * rho(t), x) for t in tt]; ax = axd["e"]
zero(ax, 0.5); ax.plot(tt, xm, **look(6))
ax.set(xlabel="$t/T$", ylabel=r"$\langle x\rangle$", yticks=[0.25, 0.5, 0.75], yticklabels=["$a/4$", "$a/2$", "$3a/4$"], ylim=(0.2, 0.8), xlim=(0, 2))
save(fig, f"{out}/PIB_superposition.png")
print("amplitude of <x>:", (max(xm) - min(xm)) / 2, "expected 16/(9 pi^2) =", 16 / (9 * np.pi**2))
