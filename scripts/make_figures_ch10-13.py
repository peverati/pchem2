"""Figures for chapters 9 to 13: helium, lithium, potential energy curves of H2+ and H2, SCF cycle, spectrum of CO.
Usage (from the project root): python3 scripts/make_figures_ch10-13.py img
(The model potential energy surface is in make_figures_pes.py.)"""
import sys
from matplotlib.patches import FancyBboxPatch, Polygon
from scipy.special import erf
from drawing import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
KJ = 2625.5                                                                # kJ/mol per hartree
KJMOL = r"(\mathrm{kJ\,mol^{-1}})"

# ---------- helium: variational energy ----------
E = lambda z: (z**2 - 4 * z + 5 / 8 * z) * KJ
z, zmin = np.linspace(1.2, 2.4, 400), 2 - 5 / 16
fig, ax = new(0.75, 2.4)
ax.plot(z, E(z), **look(1), label=r"$E(\zeta)=\zeta^2-2Z\zeta+\frac{5}{8}\zeta$"); ax.axhline(-2.90372 * KJ, color=REF, ls=":", lw=1.0, label="exact energy")
ax.plot(2.0, E(2.0), **{**mark(4, ORANGE), "markersize": 5}, label=r"$\zeta=Z=2$ (no shielding)"); ax.plot(zmin, E(zmin), **point(), label=r"minimum, $\zeta=Z-\frac{5}{16}=1.6875$")
ax.set(xlabel=r"$\zeta$", ylabel=f"$E/{KJMOL}$", xlim=(1.2, 2.4), ylim=(-7700, -5950)); ax.legend(loc="upper center", bbox_to_anchor=(0.53, 1.03))
save(fig, f"{out}/He_var.png")

# ---------- helium: ladder of approximations ----------
fig, ax = new(0.9, 2.3)
for i, (lab, e) in enumerate([("no\nrepulsion", -4.0), ("average\nrepulsion", -2.75), ("variational,\n$\\zeta=1.6875$", -((27 / 16) ** 2)), ("Hartree–Fock\nlimit", -2.86168), ("exact", -2.90372)]):
    level(ax, e * KJ, i - 0.36, i + 0.36, SPECIAL if lab == "exact" else BLACK, 1.8); ax.text(i, e * KJ - 110, f"{e * KJ:,.0f}".replace("-", "−"), ha="center", va="top", color=SPECIAL if lab == "exact" else BLACK)
    ax.text(i, -11350, lab, ha="center", va="top", fontsize=8, linespacing=1.0)
ax.set(xticks=[], ylabel=f"$E/{KJMOL}$", ylim=(-11200, -7000), xlim=(-0.6, 4.5))
save(fig, f"{out}/He_ladder.png")

# ---------- lithium: penetration ----------
r = np.linspace(0, 12, 1200)


def P(n, l, Z):
    q = Z * r
    R = {(1, 0): 2 * Z**1.5 * np.exp(-q), (2, 0): Z**1.5 / (2 * np.sqrt(2)) * (2 - q) * np.exp(-q / 2), (2, 1): Z**1.5 / (2 * np.sqrt(6)) * q * np.exp(-q / 2)}[n, l]
    return r**2 * R**2


fig, ax = new(0.75, 2.1)
ax.fill_between(r, P(1, 0, 2.69), color=REGION, lw=0, label="Li $1s^2$ core"); ax.plot(r, P(2, 0, 1.28), **look(1), label="$2s$"); ax.plot(r, P(2, 1, 1.28), **look(2), label="$2p$")
ax.plot(2 / 1.28, 0, clip_on=False, **point()); ax.annotate("inner lobe of $2s$\npenetrates the core", xy=(0.5, 0.055), xytext=(1.7, 0.62), arrowprops=arrow(lw=0.7, size=7))
ax.set(xlabel="$r/a_0$", ylabel=r"$r^2|R_{n\ell}(r)|^2\,a_0$", xlim=(0, 12), ylim=(0, None)); ax.legend()
save(fig, f"{out}/Li_penetration.png")

# ---------- H2: potential energy curve (Morse), harmonic approximation, and vibrational levels ----------
De, Re, a = 0.1745, 1.401, 1.0288; w = 4401.2 / 219474.6; wx = w**2 / (4 * De); R = np.linspace(0.6, 6, 600)
fig, ax = new(0.8, 2.5); zero(ax)
for v in range(14):
    Ev = w * (v + 0.5) - wx * (v + 0.5) ** 2 - De
    if Ev > 0:
        break
    s = np.sqrt((Ev + De) / De); r2 = Re - np.log(1 - s) / a if s < 1 else 6                    # classical turning points
    ax.plot([Re - np.log(1 + s) / a, min(r2, 6)], [Ev * KJ] * 2, color="#999999", ls="-", lw=0.5, zorder=1)
ax.plot(R, (De * (1 - np.exp(-a * (R - Re))) ** 2 - De) * KJ, **look(1), label="potential energy curve $U(R)$"); ax.plot(R, (De * a**2 * (R - Re) ** 2 - De) * KJ, **look(2), label="harmonic approximation")
E0 = (w * 0.5 - wx * 0.25 - De) * KJ
for x, e, lab, c in ((4.5, -De * KJ, "$D_e$", BLACK), (5.3, E0, "$D_0$", WINE)):
    arr(ax, (x, 0), (x, e), c, 0.9, 7, "<|-|>"); ax.plot([Re if e < -450 else 1.7, x], [e, e], color=REF, ls=":", lw=0.7); ax.text(x + 0.1, e / 2, lab, color=c, va="center")
ax.plot(Re, -De * KJ, **point()); ax.text(Re, -De * KJ - 14, "$R_e$", color=SPECIAL, ha="center", va="top")
ax.set(xlabel="$R/a_0$", ylabel=f"$E/{KJMOL}$", xlim=(0.6, 6), ylim=(-560, 300)); ax.legend(loc="upper right")
save(fig, f"{out}/H2_PEC.png")

# ---------- SCF cycle ----------
fig, ax = new(0.6, 3.5); canvas(ax, (0, 1.13), (0.045, 0.975)); X, W, H = 0.40, 0.76, 0.085


def box(y, t, fc=tint(CYAN, 0.18), ec=CYAN):
    ax.add_patch(FancyBboxPatch((X - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.008,rounding_size=0.015", fc=fc, ec=ec, lw=0.9)); ax.text(X, y, t, ha="center", va="center", fontsize=8, linespacing=1.0)


ys = [0.92, 0.80, 0.68, 0.56, 0.44]
for y, t in zip(ys, ("choose basis functions $f_i$ and\nnuclear geometry $\\mathbf{R}_a$", "calculate integrals\n$S_{ij}$, $K_{ij}$, $V_{ij}$, $V_{ijkl}$", "guess the coefficients $c_i$\n(the occupied orbitals)",
                     "build the Fock operator\nfrom the current orbitals", "solve the secular determinant:\nnew orbitals and energies")):
    box(y, t)
gap = H / 2 + 0.01; yd, dw, dh, yf = 0.285, 0.27, 0.07, 0.115
for y1, y2 in zip(ys[:-1], ys[1:]):
    arr(ax, (X, y1 - gap), (X, y2 + gap), lw=0.9, size=7)
arr(ax, (X, ys[-1] - gap), (X, yd + dh), lw=0.9, size=7)
ax.add_patch(Polygon([(X, yd + dh), (X + dw, yd), (X, yd - dh), (X - dw, yd)], fc=tint(ORANGE, 0.18), ec=ORANGE, lw=0.9)); ax.text(X, yd, "converged?", ha="center", va="center", fontsize=8)
box(yf, "done: final energy\nand orbitals", tint(GREEN, 0.18), GREEN); arr(ax, (X, yd - dh), (X, yf + gap), GREEN, 1.1, 7); ax.text(X + 0.03, (yd - dh + yf + gap) / 2, "yes", color=GREEN, va="center", fontsize=8, weight="bold")
xr = X + W / 2 + 0.07; ax.plot([X + dw, xr, xr], [yd, yd, ys[3]], color=WINE, ls="-", lw=1.1); arr(ax, (xr, ys[3]), (X + W / 2 + 0.01, ys[3]), WINE, 1.1, 7)
ax.text(X + dw + 0.03, yd + 0.008, "no", color=WINE, va="bottom", fontsize=8, weight="bold"); ax.text(xr + 0.02, (yd + ys[3]) / 2, "update the\norbitals\nand repeat", color=WINE, fontsize=8, va="center", linespacing=1.0)
save(fig, f"{out}/SCF_cycle.png")


# ---------- H2+: LCAO energies (zeta = 1, analytic integrals) ----------
def h2p(R):
    S = np.exp(-R) * (1 + R + R**2 / 3); J = -1 / R + np.exp(-2 * R) * (1 + 1 / R); K = -np.exp(-R) * (1 + R); Haa, Hab = -0.5 + J, -0.5 * S + K
    return S, (Haa + Hab) / (1 + S) + 1 / R + 0.5, (Haa - Hab) / (1 - S) + 1 / R + 0.5


R = np.linspace(0.8, 8, 500); S, Ep, Em = h2p(R); i0 = np.argmin(Ep)
fig, ax = new(0.8, 2.3); zero(ax)
ax.plot(R, Ep * KJ, color=CYAN, ls=LONG, label=r"$E_+$ (bonding, $\varphi_+$)"); ax.plot(R, Em * KJ, color=WINE, ls=SHORT, label=r"$E_-$ (antibonding, $\varphi_-$)")
ax.plot(R[i0], Ep[i0] * KJ, **point(), label=f"LCAO minimum, $R={R[i0]:.2f}\\,a_0$"); ax.plot(2.0, -0.1026 * KJ, **mark(5, BLACK), label=r"exact minimum, $R=2.00\,a_0$")
ax.text(7.95, -40, r"H + H$^+$", ha="right", va="top")
ax.set(xlabel="$R/a_0$", ylabel=rf"$[E-E(\mathrm{{H}}+\mathrm{{H}}^+)]/{KJMOL}$", xlim=(0.8, 8), ylim=(-320, 500)); ax.legend()
save(fig, f"{out}/H2p_PEC.png")
print("H2+ LCAO minimum:", R[i0], Ep[i0], Ep[i0] * KJ, "S=", S[i0])

# ---------- H2+: maps and profiles of the orbitals at R = 2 a0 ----------
Rb = 2.0; Sb = np.exp(-Rb) * (1 + Rb + Rb**2 / 3)
Xg, Zg = np.meshgrid(np.linspace(-3, 3, 400), np.linspace(-3.5, 3.5, 450))
ag, bg = (np.exp(-np.sqrt(Xg**2 + (Zg + s * Rb / 2) ** 2)) / np.sqrt(np.pi) for s in (1, -1))
fig, axs = new(0.9, 2.45, 1, 2, sharey=True)
for ax, f, t in zip(axs, [(ag + bg) / np.sqrt(2 + 2 * Sb), (ag - bg) / np.sqrt(2 - 2 * Sb)], [r"$\varphi_+$ (bonding, $\sigma_g$)", r"$\varphi_-$ (antibonding, $\sigma_u$)"]):
    m = np.abs(f).max(); ax.contourf(Zg, Xg, f, levels=np.linspace(-m, m, 41), cmap=SIGN_MAP); ax.plot([-Rb / 2, Rb / 2], [0, 0], **mark(1, BLACK))
    ax.spines[["top", "right"]].set_visible(True); ax.set(title=t, aspect="equal", xlabel="$z/a_0$", xticks=[-2, 0, 2], yticks=[-2, 0, 2])
axs[1].axvline(0, color=SPECIAL, ls="-", lw=1.2); axs[0].set_ylabel("$x/a_0$")
save(fig, f"{out}/H2p_MO_maps.png")

zl = np.linspace(-4, 4, 801); al, bl = (np.exp(-np.abs(zl + s * Rb / 2)) / np.sqrt(np.pi) for s in (1, -1)); pp, pm = (al + bl) / np.sqrt(2 + 2 * Sb), (al - bl) / np.sqrt(2 - 2 * Sb)
fig, axs = new(1.0, 2.1, 1, 2); grey = dict(color=REF, ls=DOTTED, lw=1.0)
axs[0].plot(zl, al, **grey, label="$a$, $b$"); axs[0].plot(zl, bl, **grey); axs[1].plot(zl, (al**2 + bl**2) / 2, **grey, label=r"$\frac{1}{2}(a^2+b^2)$")
for ax, p, m, lab in ((axs[0], pp, pm, r"$\varphi_%s$"), (axs[1], pp**2, pm**2, r"$|\varphi_%s|^2$")):
    ax.plot(zl, p, color=CYAN, ls=LONG, label=lab % "+"); ax.plot(zl, m, color=WINE, ls=SHORT, label=lab % "-"); ax.set(xlabel="$z/a_0$", xlim=(-4, 4))
    for s in (-1, 1):
        ax.axvline(s, color="#BBBBBB", ls="-", lw=0.6, zorder=0)
axs[0].plot(0, 0, **point()); axs[0].set(ylabel=r"$\varphi/a_0^{-3/2}$", ylim=(-0.62, 0.65)); axs[1].set(ylabel=r"$|\varphi|^2/a_0^{-3}$", ylim=(0, 0.31))
[a.legend(loc="lower center", ncol=3, columnspacing=0.8, handlelength=1.9, handletextpad=0.4, bbox_to_anchor=(0.48, 0.99)) for a in axs]
save(fig, f"{out}/H2p_MO_lines.png")

# ---------- H2 in a minimal STO-3G basis: RHF and full CI (as in Szabo and Ostlund) ----------
cST = np.array([0.444635, 0.535328, 0.154329])
aST0 = np.array([0.109818, 0.405771, 2.22766])
aST = aST0 * 1.24**2
def F0(t):
    return np.where(t < 1e-8, 1 - t / 3, 0.5 * np.sqrt(np.pi / np.maximum(t, 1e-12)) * erf(np.sqrt(np.maximum(t, 1e-12))))
def ints(R):
    norm = (2 * aST / np.pi) ** 0.75
    cen = [0.0, R]
    S = np.zeros((2, 2)); T = np.zeros((2, 2)); V = np.zeros((2, 2)); G = np.zeros((2, 2, 2, 2))
    for i in range(2):
        for j in range(2):
            for p in range(3):
                for q in range(3):
                    a, b = aST[p], aST[q]
                    d = cen[i] - cen[j]
                    pre = cST[p] * cST[q] * norm[p] * norm[q]
                    s = (np.pi / (a + b))**1.5 * np.exp(-a * b / (a + b) * d**2)
                    S[i, j] += pre * s
                    T[i, j] += pre * a * b / (a + b) * (3 - 2 * a * b / (a + b) * d**2) * s
                    P = (a * cen[i] + b * cen[j]) / (a + b)
                    for Cn in cen:
                        V[i, j] += -pre * 2 * np.pi / (a + b) * np.exp(-a * b / (a + b) * d**2) * F0((a + b) * (P - Cn)**2)
    for i in range(2):
        for j in range(2):
            for k_ in range(2):
                for l in range(2):
                    val = 0
                    for p in range(3):
                        for q in range(3):
                            for r_ in range(3):
                                for s_ in range(3):
                                    a, b, c, d = aST[p], aST[q], aST[r_], aST[s_]
                                    pre = cST[p] * cST[q] * cST[r_] * cST[s_] * norm[p] * norm[q] * norm[r_] * norm[s_]
                                    P = (a * cen[i] + b * cen[j]) / (a + b)
                                    Q = (c * cen[k_] + d * cen[l]) / (c + d)
                                    val += pre * 2 * np.pi**2.5 / ((a + b) * (c + d) * np.sqrt(a + b + c + d)) * \
                                        np.exp(-a * b / (a + b) * (cen[i] - cen[j])**2 - c * d / (c + d) * (cen[k_] - cen[l])**2) * \
                                        F0((a + b) * (c + d) / (a + b + c + d) * (P - Q)**2)
                    G[i, j, k_, l] = val
    return S, T + V, G
def h2(R):
    S, h, G = ints(R)
    s = S[0, 1]
    Cg = np.array([1, 1]) / np.sqrt(2 + 2 * s)
    Cu = np.array([1, -1]) / np.sqrt(2 - 2 * s)
    def mo2(C1, C2, C3, C4):
        return np.einsum("i,j,k,l,ijkl->", C1, C2, C3, C4, G)
    hg, hu = Cg @ h @ Cg, Cu @ h @ Cu
    Jgg, Juu, Kgu = mo2(Cg, Cg, Cg, Cg), mo2(Cu, Cu, Cu, Cu), mo2(Cg, Cu, Cu, Cg)
    E1 = 2 * hg + Jgg + 1 / R
    E2 = 2 * hu + Juu + 1 / R
    Hci = np.array([[E1, Kgu], [Kgu, E2]])
    return E1, np.linalg.eigvalsh(Hci)[0]
from scipy.optimize import minimize_scalar
def h2opt(R):
    global aST
    out = []
    for k_ in (0, 1):
        def f(zeta):
            global aST
            aST = aST0 * zeta**2
            return h2(R)[k_]
        r_ = minimize_scalar(f, bounds=(0.8, 1.6), method="bounded", options=dict(xatol=1e-5))
        out.append((r_.fun, r_.x))
    return out[0][0], out[1][0], out[0][1], out[1][1]
Rs = np.linspace(0.7, 7, 110)
full = np.array([h2opt(x) for x in Rs])
res = full[:, :2]
Einf = res[-1, 1]   # CI correctly goes to two H atoms
fig, ax = new(0.8, 2.3); zero(ax)
ax.plot(Rs, (res[:, 0] - Einf) * KJ, **look(1), label="Hartree–Fock (RHF)"); ax.plot(Rs, (res[:, 1] - Einf) * KJ, **look(2), label="with configuration interaction"); ax.text(6.95, -15, "H + H", ha="right", va="top")
ax.set(xlabel="$R/a_0$", ylabel=rf"$[E-E(\mathrm{{H}}+\mathrm{{H}})]/{KJMOL}$", xlim=(0.7, 7), ylim=(-450, 600)); ax.legend(loc="upper left", bbox_to_anchor=(0.06, 1.0))
save(fig, f"{out}/H2_HF_CI.png")
im = np.argmin(res[:, 0]); print("H2 STO-3G RHF minimum", Rs[im], (res[im] - Einf) * KJ, "zeta", full[im, 2:], "RHF at R = 7:", (res[-1, 0] - Einf) * KJ)

# ---------- CO: rotational populations and pure rotational spectrum at 298 K ----------
B, kT = 1.9313, 0.695035 * 298.15                                          # cm^-1
J = np.arange(41); pop = (2 * J + 1) * np.exp(-B * J * (J + 1) / kT); pop /= pop.sum(); Jmax = np.sqrt(kT / (2 * B)) - 0.5
fig, axs = new(1.0, 1.95, 1, 2)
axs[0].bar(J, pop, color=BLACK, width=0.6); axs[0].axvline(Jmax, **look(6)); axs[0].text(Jmax + 0.8, 0.088, f"$J_{{\\mathrm{{max}}}}\\approx{Jmax:.1f}$", color=SPECIAL, va="center")
axs[0].set(xlabel="$J$", ylabel="$N_J/N$", xlim=(-1, 35), ylim=(0, 0.092))
nu = 2 * B * (J + 1); inten = pop * (J + 1) / (2 * J + 1) * nu; inten /= inten.max(); axs[1].vlines(nu, 0, inten, color=CYAN, lw=1.1)
axs[1].set(xlabel=r"$\tilde{\nu}/\mathrm{cm}^{-1}$", ylabel=r"$I/I_{\mathrm{max}}$", xlim=(0, 140), ylim=(0, 1.08))
save(fig, f"{out}/CO_rot.png"); print("CO Jmax", Jmax)

# ---------- CO: fundamental rovibrational band ----------
nu0, B1, B0 = 2143.27, 1.9050, 1.9225; br = {"P": ([], []), "R": ([], [])}
for j in range(40):
    p = np.exp(-B0 * j * (j + 1) / kT)
    br["R"][0].append(nu0 + B1 * (j + 1) * (j + 2) - B0 * j * (j + 1)); br["R"][1].append(p * (j + 1))
    if j:
        br["P"][0].append(nu0 + B1 * (j - 1) * j - B0 * j * (j + 1)); br["P"][1].append(p * j)
top = max(br["P"][1] + br["R"][1]); fig, ax = new(0.9, 2.0)
for key, c, x in (("P", CYAN, 2055), ("R", WINE, 2238)):
    ax.vlines(br[key][0], 0, np.array(br[key][1]) / top, color=c, lw=1.0); ax.text(x, 0.8, f"{key}-branch\n$\\Delta J={'-' if key == 'P' else '+'}1$", ha="center", va="center", color=c)
ax.axvline(nu0, ymax=0.93, **look(6)); ax.text(nu0, 1.1, r"$\tilde{\nu}_0$ (no Q-branch)", color=SPECIAL, ha="center", va="bottom")
ax.set(xlabel=r"$\tilde{\nu}/\mathrm{cm}^{-1}$", ylabel=r"$I/I_{\mathrm{max}}$", xlim=(2000, 2290), ylim=(0, 1.17), yticks=[0, 0.5, 1])
save(fig, f"{out}/CO_rovib.png")
