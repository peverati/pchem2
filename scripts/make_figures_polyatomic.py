"""Figures for chapter 13 (polyatomic molecules): water MO diagram, localized
orbitals of water, and Hückel theory.

The water orbitals are rebuilt from the STO-3G basis set at the geometry used in
the text (R(OH) = 0.95 Å, angle = 104.5°), using the MO coefficients reported in
eq. (eigenvalMO). The script first checks that the rebuilt basis reproduces the
overlap matrix of eq. (smatrix).

Usage (from the project root):  python3 scripts/make_figures_polyatomic.py img
"""
import sys
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
EV = 27.2114

# ------------------------------------------------------------------ geometry and basis
R = 0.95 / 0.529177
th = np.radians(104.5 / 2)
O = np.array([0.0, 0.0, 0.0])
Ha = np.array([0.0, R * np.sin(th), -R * np.cos(th)])
Hb = np.array([0.0, -R * np.sin(th), -R * np.cos(th)])

h_a = np.array([3.42525091, 0.62391373, 0.16885540]); h_c = np.array([0.15432897, 0.53532814, 0.44463454])
o1_a = np.array([130.7093200, 23.8088610, 6.4436083]); o1_c = h_c
o2_a = np.array([5.0331513, 1.1695961, 0.3803890])
o2s_c = np.array([-0.09996723, 0.39951283, 0.70011547])
o2p_c = np.array([0.15591627, 0.60768372, 0.39195739])

# basis: (center, exponents, coefficients, angular part: None, 0=x, 1=y, 2=z)
basis = [(O, o1_a, o1_c, None), (O, o2_a, o2s_c, None), (O, o2_a, o2p_c, 0),
         (O, o2_a, o2p_c, 1), (O, o2_a, o2p_c, 2), (Ha, h_a, h_c, None), (Hb, h_a, h_c, None)]


def evaluate(bf, X, Y, Z):
    cen, a, c, ang = bf
    dx, dy, dz = X - cen[0], Y - cen[1], Z - cen[2]
    r2 = dx**2 + dy**2 + dz**2
    val = 0
    for ai, ci in zip(a, c):
        if ang is None:
            N = (2 * ai / np.pi) ** 0.75
            val = val + ci * N * np.exp(-ai * r2)
        else:
            N = (2 * ai / np.pi) ** 0.75 * 2 * np.sqrt(ai)
            val = val + ci * N * np.exp(-ai * r2)
    if ang is not None:
        val = val * (dx, dy, dz)[ang]
    return val


# 3D grid for numerical integrals
g = np.linspace(-6, 6, 121)
X, Y, Z = np.meshgrid(g, g, g, indexing="ij")
dV = (g[1] - g[0]) ** 3
F = np.array([evaluate(bf, X, Y, Z) for bf in basis])
S_num = np.einsum("ixyz,jxyz->ij", F, F) * dV

S_text = np.array([
    [1.000, 0.237, 0, 0, 0, 0.055, 0.055],
    [0.237, 1.000, 0, 0, 0, 0.479, 0.479],
    [0, 0, 1.000, 0, 0, 0, 0],
    [0, 0, 0, 1.000, 0, 0.313, -0.313],
    [0, 0, 0, 0, 1.000, -0.242, -0.242],
    [0.055, 0.479, 0, 0.313, -0.242, 1.000, 0.256],
    [0.055, 0.479, 0, -0.313, -0.242, 0.256, 1.000]])
print("max |S_num - S_text| (core 1s excluded):", np.abs(S_num - S_text)[1:, 1:].max())

E = np.array([-20.24094, -1.27218, -0.62173, -0.45392, -0.39176, 0.61293, 0.75095])
Cmo = np.array([
    [.99411, -.23251, .00000, -.10356, .00000, -.13340, .00000],
    [.02672, .83085, .00000, .53920, .00000, .89746, .00000],
    [.00000, .00000, .00000, .00000, 1.0000, .00000, .00000],
    [.00000, .00000, .60677, .00000, .00000, .00000, .99474],
    [-.00442, -.13216, .00000, .77828, .00000, -.74288, .00000],
    [-.00605, .15919, .44453, -.27494, .00000, -.80246, -.84542],
    [-.00605, .15919, -.44453, -.27494, .00000, -.80246, .84542]])
print("diag of C^T S C:", np.round(np.diag(Cmo.T @ S_text @ Cmo), 3))
print("Koopmans IEs (eV):", np.round(-E[:5] * EV, 2))

# ------------------------------------------------------------------ Foster-Boys localization of the 4 valence MOs
Cv = Cmo[:, 1:5].copy()
def centroids(Cv):
    phi = np.einsum("mi,mxyz->ixyz", Cv, F)
    dens = phi**2 * dV
    n = dens.sum(axis=(1, 2, 3))
    return np.array([(dens * X).sum(axis=(1, 2, 3)), (dens * Y).sum(axis=(1, 2, 3)), (dens * Z).sum(axis=(1, 2, 3))]).T / n[:, None]
def boys(Cv):
    return (centroids(Cv) ** 2).sum()
for sweep in range(30):
    changed = False
    for i in range(4):
        for j in range(i + 1, 4):
            best, bestg = boys(Cv), 0.0
            for gam in np.linspace(-np.pi / 4, np.pi / 4, 91):
                T = Cv.copy()
                ci, cj = Cv[:, i], Cv[:, j]
                T[:, i] = np.cos(gam) * ci + np.sin(gam) * cj
                T[:, j] = -np.sin(gam) * ci + np.cos(gam) * cj
                b = boys(T)
                if b > best + 1e-7:
                    best, bestg = b, gam
            if bestg != 0.0:
                ci, cj = Cv[:, i].copy(), Cv[:, j].copy()
                Cv[:, i] = np.cos(bestg) * ci + np.sin(bestg) * cj
                Cv[:, j] = -np.sin(bestg) * ci + np.cos(bestg) * cj
                changed = True
    if not changed:
        break
cen = centroids(Cv)
print("LMO centroids (a0):\n", np.round(cen, 3))
lp = [k for k in range(4) if abs(cen[k, 0]) > 0.1]
bd = [k for k in range(4) if k not in lp]
v1, v2 = cen[lp[0]], cen[lp[1]]
ang_lp = np.degrees(np.arccos(v1 @ v2 / np.linalg.norm(v1) / np.linalg.norm(v2)))
w1, w2 = cen[bd[0]], cen[bd[1]]
ang_bd = np.degrees(np.arccos(w1 @ w2 / np.linalg.norm(w1) / np.linalg.norm(w2)))
print(f"angle between lone-pair centroids: {ang_lp:.1f} deg; between bond centroids: {ang_bd:.1f} deg")
np.savetxt(f"{out}/../scripts/water_LMO_coefficients.txt" if out == "img" else f"{out}/water_LMO_coefficients.txt",
           Cv, fmt="%9.5f", header="Boys-localized valence MOs of water (columns), basis order as in eq. eigenvalMO")

# ------------------------------------------------------------------ plots of localized orbitals
def plane_map(coeffs, plane):
    s = np.linspace(-3.2, 3.2, 300)
    A, B = np.meshgrid(s, s)
    if plane == "yz":
        XX, YY, ZZ = 0 * A, A, B
    else:
        XX, YY, ZZ = A, 0 * A, B
    f = sum(c * evaluate(bf, XX, YY, ZZ) for c, bf in zip(coeffs, basis))
    return A, B, f

H_AT, O_AT = {**mark(1, BLACK, open=True), "markersize": 4.2}, {**mark(1, BLACK), "markersize": 4.2}        # H open, O filled
fig, axs = new(0.8, 3.95, 2, 2)
panels = [(bd[0], "yz", "O–H bond\n(molecular plane)"), (bd[1], "yz", "O–H bond\n(molecular plane)"), (lp[0], "xz", "lone pair\n(perpendicular plane)"), (lp[1], "xz", "lone pair\n(perpendicular plane)")]
for ax, (k, plane, title) in zip(axs.flat, panels):
    v = Cv[:, k]
    if sum(c * evaluate(bf, *map(np.array, cen[k])) for c, bf in zip(v, basis)) < 0:                      # positive at the centroid
        v = -v
    A, B, f = plane_map(v, plane); m = np.abs(f).max() * 0.6
    ax.contourf(A, B, np.clip(f, -m, m), levels=np.linspace(-m, m, 41), cmap=SIGN_MAP); ax.plot(0, 0, **O_AT)
    if plane == "yz":
        for H in (Ha, Hb):
            ax.plot(H[1], H[2], **H_AT)
    else:                                                                  # the H atoms are out of this plane (y = +/- 1.42 a0)
        ax.plot([0, 0], [-0.25, Ha[2]], color=REF, ls=":", lw=0.9); ax.plot(0, Ha[2], **H_AT); ax.text(0, Ha[2] - 0.3, "2 H (projected)", fontsize=8, ha="center", va="top")
    ax.spines[["top", "right"]].set_visible(True); ax.set_title(title, linespacing=1.0)
    ax.set(xlabel="$y/a_0$" if plane == "yz" else "$x/a_0$", ylabel="$z/a_0$", aspect="equal", xticks=[-2, 0, 2], yticks=[-2, 0, 2])
save(fig, f"{out}/H2O_LMO.png")

# ------------------------------------------------------------------ MO diagram of water (occupied cyan, unoccupied wine)
fig, ax = new(0.85, 3.1)
names = ["$1a_1$", "$2a_1$", "$1b_2$", "$3a_1$", "$1b_1$", "$4a_1$", "$2b_2$"]
s, p, h = -1.05, -0.39, -0.47                                              # atomic levels: qualitative positions
for k in range(1, 7):
    col = CYAN if k < 5 else WINE; level(ax, E[k], 2.5, 3.3, col); spins(ax, {3: 2.72, 4: 3.08}.get(k, 2.9), E[k], 2, 0.16, 0.085) if k < 5 else None
    ax.text(3.45, E[k] + {4: 0.022, 3: -0.022}.get(k, 0), f"MO{k + 1}: {names[k]} (${E[k]:+.3f}$)", va="center", color=col, bbox=dict(fc="white", ec="none", pad=0.2))
level(ax, s, 0.3, 0.9); ax.text(0.6, s - 0.05, "O $2s$", ha="center", va="top"); ax.text(0.6, p - 0.05, "O $2p$", ha="center", va="top")
for dx in (-0.25, 0, 0.25):
    level(ax, p, 0.6 + dx - 0.1, 0.6 + dx + 0.1)
level(ax, h, 5.75, 6.35); ax.text(6.05, h - 0.05, r"2 H $1s$", ha="center", va="top")
for k, srcs in {1: "sh", 2: "ph", 3: "sph", 4: "p", 5: "sph", 6: "ph"}.items():
    for q in srcs:
        a, b = {"s": ((0.92, s), (2.48, E[k])), "p": ((0.98, p), (2.48, E[k])), "h": ((5.73, h), (3.32, E[k]))}[q]; ax.plot(*zip(a, b), color="#999999", ls=":", lw=0.6, zorder=0)
ax.text(3.2, -1.45, "MO1: $1a_1$ (O $1s$ core) at $-20.24$, not shown", ha="center", va="center", fontsize=8)
ax.set(xlim=(0, 6.5), ylim=(-1.52, 0.85), xticks=[], ylabel=r"$\varepsilon/E_{\mathrm{h}}$"); ax.spines["bottom"].set_visible(False)
save(fig, f"{out}/H2O_MOdiagram.png")


# ------------------------------------------------------------------ Hückel theory (bonding cyan, antibonding wine)
def huckel(N, ring=False):
    M = np.diag(np.ones(N - 1), 1) + np.diag(np.ones(N - 1), -1)
    if ring:
        M[0, -1] = M[-1, 0] = 1
    return M


fig, ax = new(1.0, 2.75); ax.plot([-0.6, 7.3], [0, 0], color=REF, ls=":", lw=0.7); ax.text(-0.68, 0, r"$\alpha$", ha="right", va="center")
for i, (name, M, ne) in enumerate([("ethylene", huckel(2), 2), ("butadiene", huckel(4), 4), ("hexatriene", huckel(6), 6), ("benzene", huckel(6, True), 6)]):
    xs, counts = np.unique(np.round(np.linalg.eigvalsh(M), 6), return_counts=True)                        # E = alpha + x beta, beta < 0: larger x is lower
    for xv, cnt in zip(xs[::-1], counts[::-1]):
        for c_ in range(cnt):
            x = 2 * i + (c_ - (cnt - 1) / 2) * 0.46; level(ax, -xv, x - 0.19, x + 0.19, CYAN if xv > 0 else WINE)
            if ne > 0:
                spins(ax, x, -xv, 2, 0.12, 0.3); ne -= 2
        num = "" if abs(abs(xv) - 1) < 1e-6 else f"{abs(xv):.3g}"
        ax.text(2 * i + 0.27 + 0.23 * (cnt - 1), -xv, f"$\\alpha{'+' if xv >= 0 else '-'}{num}\\beta$", va="center", fontsize=7.5)
    ax.text(2 * i, -2.5, name, ha="center", va="center")
arr(ax, (-0.6, -2.3), (-0.6, 2.25), lw=0.8); ax.text(-0.68, 1.6, "$E$", ha="right", va="center"); canvas(ax, (-0.95, 7.4), (-2.65, 2.3))
save(fig, f"{out}/Huckel_levels.png")

# butadiene: coefficients compared with the standing waves of the particle in a box
N = 4; w, V = np.linalg.eigh(huckel(N)); order = np.argsort(-w); xx = np.linspace(0, N + 1, 300)
fig, axs = new(1.0, 1.6, 1, 4, sharey=True)
for k, ax in enumerate(axs):
    v, n, col = V[:, order[k]], k + 1, CYAN if k < 2 else WINE; pib = np.sqrt(2 / (N + 1)) * np.sin(n * np.pi * xx / (N + 1)); v = v * np.sign(v[0])
    ax.plot(xx, pib, color=REF, ls=LONG, lw=0.8); zero(ax); ax.vlines(np.arange(1, N + 1), 0, v, color=col, lw=1.8); ax.plot(np.arange(1, N + 1), v, **mark(1 if k < 2 else 2, col))
    ax.set_title(f"$\\psi_{n}$: $\\alpha{'+' if w[order[k]] > 0 else '-'}{abs(w[order[k]]):.3f}\\beta$"); ax.set(xticks=range(1, N + 1), xlabel="C atom", xlim=(0, N + 1))
axs[0].set_ylabel("$c_j$")
save(fig, f"{out}/Huckel_butadiene.png")
