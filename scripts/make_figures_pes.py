"""Model two-dimensional potential energy surface (Mueller-Brown) with its minimum
energy path, and the energy profile along the reaction coordinate (ch. 10).

The path is obtained by steepest descent from each saddle point, in both directions
along the eigenvector of the Hessian with negative curvature.

Usage (from the project root):  python3 scripts/make_figures_pes.py img
"""
import sys
from matplotlib.patheffects import withStroke
from scipy.optimize import minimize
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"

A = [-200, -100, -170, 15]; aa = [-1, -1, -6.5, 0.7]; bb = [0, 0, 11, 0.6]
cc = [-10, -10, -6.5, 0.7]; x0 = [1, 0, -0.5, -1]; y0 = [0, 0.5, 1.5, 1]
def V(p):
    x, y = p
    return sum(A[i] * np.exp(aa[i] * (x - x0[i])**2 + bb[i] * (x - x0[i]) * (y - y0[i])
                             + cc[i] * (y - y0[i])**2) for i in range(4))
def grad(p, h=1e-6):
    return np.array([(V((p[0] + h, p[1])) - V((p[0] - h, p[1]))) / (2 * h),
                     (V((p[0], p[1] + h)) - V((p[0], p[1] - h))) / (2 * h)])
def hess(p, h=1e-4):
    g0 = lambda q: grad(q)
    H = np.zeros((2, 2))
    for i in range(2):
        e = np.zeros(2); e[i] = h
        H[:, i] = (g0(p + e) - g0(p - e)) / (2 * h)
    return 0.5 * (H + H.T)

mins = [minimize(V, g).x for g in [(-0.55, 1.45), (-0.05, 0.47), (0.6, 0.03)]]          # A, B, C
saddles = [minimize(lambda p: np.sum(grad(p)**2), g, method="Nelder-Mead",
                    options=dict(xatol=1e-10, fatol=1e-14, maxiter=4000)).x
           for g in [(-0.82, 0.62), (0.21, 0.29)]]                                       # TS1, TS2

def descend(start, step=2e-3, nmax=20000):
    path = [start.copy()]
    p = start.copy()
    for _ in range(nmax):
        g = grad(p)
        n = np.linalg.norm(g)
        if n < 1e-3 or min(np.linalg.norm(p - m) for m in mins) < 3 * step:
            break
        q = p - step * g / n
        if V(q) > V(p):          # overshooting the bottom of the valley
            break
        p = q
        path.append(p.copy())
    path.append(min(mins, key=lambda m: np.linalg.norm(p - m)).copy())
    return np.array(path)

segments = []
for ts in saddles:
    w, U = np.linalg.eigh(hess(ts))
    v = U[:, 0]
    a = descend(ts + 0.01 * v)
    b = descend(ts - 0.01 * v)
    segments.append((a, b))
# assemble A -> TS1 -> B -> TS2 -> C
def ends_near(seg, target):
    return np.linalg.norm(seg[-1] - target) < 0.05
pieces = []
for (a, b), (start_min, end_min) in zip(segments, [(mins[0], mins[1]), (mins[1], mins[2])]):
    first, second = (a, b) if ends_near(a, start_min) else (b, a)
    pieces.append(np.vstack([first[::-1], second]))
path = np.vstack([pieces[0], pieces[1][1:]])
s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
s = s / s[-1]
Epath = np.array([V(p) for p in path])

# ---------- figure ----------
labels, ts_labels = ["A", "B", "C"], [r"TS$_1$", r"TS$_2$"]
MIN = {**mark(1, BLACK, open=True), "markersize": 5}                      # minima: open circles; transition states: filled diamonds
TS = {**mark(3, WINE), "markersize": 4.6, "markeredgecolor": "white", "markeredgewidth": 0.6}
fig, (ax, ax2) = new(1.0, 2.25, 1, 2, width_ratios=[1.25, 1]); fig.get_layout_engine().set(wspace=0.06)
X, Y = np.meshgrid(np.linspace(-1.5, 1.2, 400), np.linspace(-0.4, 2.0, 400)); Z = np.minimum(V((X, Y)), 100)
halo = [withStroke(linewidth=2.0, foreground="white")]                    # letters on the map: white outline
cs = ax.contourf(X, Y, Z, levels=40, cmap=COLD_MAP); ax.contour(X, Y, Z, levels=40, colors=INK, linewidths=0.2)
ax.plot(path[:, 0], path[:, 1], color="white", ls=LONG, lw=1.2)
for m, lab, off in zip(mins, labels, [(7, 3), (6, 5), (1, 7)]):
    ax.plot(*m, **MIN); ax.annotate(lab, m, xytext=off, textcoords="offset points", weight="bold", path_effects=halo)
for ts, lab, off in zip(saddles, ts_labels, [(-21, -3), (7, 6)]):
    ax.plot(*ts, **TS); ax.annotate(lab, ts, xytext=off, textcoords="offset points", color=WINE, path_effects=halo)
ax.set(xlabel="$q_1$", ylabel="$q_2$", title="(a) potential energy surface")
cb = fig.colorbar(cs, ax=ax, fraction=0.05, pad=0.02, ticks=[-150, -100, -50, 0, 50, 100]); cb.set_label("$E$ (arbitrary units)", fontsize=8.5); cb.ax.tick_params(labelsize=7.5)
ax2.plot(s, Epath, **look(1))
idx = lambda pts: [np.argmin(np.linalg.norm(path - p, axis=1)) for p in pts]
for i, lab in zip(idx(mins), labels):
    ax2.plot(s[i], Epath[i], clip_on=False, **MIN); ax2.annotate(lab, (s[i], Epath[i]), xytext=(0, -6), textcoords="offset points", ha="center", va="top", weight="bold")
for i, lab in zip(idx(saddles), ts_labels):
    ax2.plot(s[i], Epath[i], **TS); ax2.annotate(lab, (s[i], Epath[i]), xytext=(0, 5), textcoords="offset points", ha="center", va="bottom", color=WINE)
iA, iT = idx(mins)[0], idx(saddles)[0]; xa = s[iT] + 0.05                 # activation energy for A -> B
arr(ax2, (xa, Epath[iA]), (xa, Epath[iT]), SPECIAL, 0.9, 7, "<|-|>"); ax2.plot([s[iA], xa], [Epath[iA]] * 2, color=REF, ls=":", lw=0.7); ax2.plot([s[iT], xa], [Epath[iT]] * 2, color=REF, ls=":", lw=0.7)
ax2.text(xa + 0.03, Epath[iA] * 0.72 + Epath[iT] * 0.28, r"$E_{\mathrm{a}}$", color=SPECIAL, va="center")
ax2.set(xlabel="reaction coordinate", ylabel="$E$ (arbitrary units)", xticks=[], title="(b) energy along the path", ylim=(Epath.min() - 22, Epath.max() + 20))
save(fig, f"{out}/PES_2D.png")
print("minima energies", [round(V(m), 1) for m in mins], "TS energies", [round(V(t), 1) for t in saddles])
