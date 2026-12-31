"""Three-dimensional figures of water for chapter 12: the seven molecular orbitals (isodensity surfaces, from the STO-3G
coefficients in the text) and the electrostatic potential on an isodensity surface (Hartree-Fock/STO-3G).
Usage (from the project root): python3 scripts/make_figures_water3d.py img      (needs pyscf and scikit-image)"""
import sys
from pyscf import dft, gto, scf
from solid import *

out = sys.argv[1] if len(sys.argv) > 1 else "img"
R, th = 0.95 / 0.529177, np.radians(104.5 / 2); O, Ha, Hb = np.zeros(3), np.array([0, R * np.sin(th), -R * np.cos(th)]), np.array([0, -R * np.sin(th), -R * np.cos(th)])
mol = gto.M(atom=[("O", O), ("H", Ha), ("H", Hb)], unit="Bohr", basis="sto-3g", verbose=0); mf = scf.RHF(mol).run(); C = mf.mo_coeff
print("E =", mf.e_tot, " orbital energies:", np.round(mf.mo_energy, 5))
SHIFT, VIEW = np.array([0, 0, 0.55]), (14, 24)                             # centers the molecule in the panel
atoms = [(sphere(O + SHIFT, 0.42), "#5A0109", 1.0, True), (sphere(Ha + SHIFT, 0.30), "#EEEEEE", 1.0, True), (sphere(Hb + SHIFT, 0.30), "#EEEEEE", 1.0, True), (stick(O + SHIFT, Ha + SHIFT, 0.11), "#999999", 1.0, True), (stick(O + SHIFT, Hb + SHIFT, 0.11), "#999999", 1.0, True)]


def on_grid(L, n):
    s = np.linspace(-L, L, n); return np.stack(np.meshgrid(s, s, s, indexing="ij"), -1).reshape(-1, 3) - SHIFT


# ---------- molecular orbitals ----------
L, n = 4.6, 75; ao = dft.numint.eval_ao(mol, on_grid(L, n)); TEXT = ["$1a_1$\nO $1s$ core", "$2a_1$\nbonding, all atoms", "$1b_2$\nO–H bonds", "$3a_1$\nin-plane lone pair", "$1b_1$\nout-of-plane\nlone pair", "$4a_1$\nantibonding", "$2b_2$\nantibonding"]
fig = plt.figure(figsize=(4.05, 2.75), layout="none"); W = 1.0125
for k in range(7):
    f = (ao @ C[:, k]).reshape(n, n, n); s = np.sign(f.ravel()[np.argmin(np.linalg.norm(on_grid(L, n) - (Ha if k in (2, 6) else (O + (0.6, 0, 0)) if k == 4 else (O + (0, 0, 0.6)) if k == 3 else (Ha + Hb) / 2 if k in (1, 5) else O), axis=1))]); f = f * s
    col, row = (k, 0) if k < 4 else (k - 4 + 0.5, 1); x, y = col * W, (1.72, 0.40)[row] - 0.03
    scene(panel(fig, x - 0.05, y - 0.05, W + 0.1, W + 0.1, 2.9, *VIEW, 1.5), *atoms, (iso(f, 0.1, L), POS, 0.55, True), (iso(-f, 0.1, L), NEG, 0.55, True)); label(fig, x + W / 2, y + 0.0, f"MO{k + 1}: {TEXT[k]}", fontsize=7.5, va="top")
save(fig, f"{out}/H2O_MOs.png")

# ---------- electrostatic potential on the 0.02 surface ----------
n = 91; ao = dft.numint.eval_ao(mol, on_grid(L, n)); dm = mf.make_rdm1(); rho = np.einsum("pi,ij,pj->p", ao, dm, ao).reshape(n, n, n); faces = iso(rho, 0.02, L); mid = faces[:, :3].mean(1) - SHIFT
V = sum(mol.atom_charge(i) / np.linalg.norm(mid - mol.atom_coord(i), axis=1) for i in range(3)) - np.concatenate([np.einsum("pij,ij->p", mol.intor("int1e_grids", grids=g), dm) for g in np.array_split(mid, len(mid) // 1500 + 1)])
print("potential on the surface:", V.min(), "to", V.max(), " electrons:", rho.sum() * (2 * L / (n - 1)) ** 3); top = float(sys.argv[2]) if len(sys.argv) > 2 else 0.18; cmap = SIGN_MAP.reversed()
fig = plt.figure(figsize=(2.7, 1.9), layout="none"); scene(panel(fig, 0.0, 0.0, 1.95, 1.9, 2.75, 14, 24, 1.5), *atoms, (faces, cmap(np.clip(V / top, -1, 1) / 2 + 0.5), 0.72, True))
cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(-top, top), cmap), cax=fig.add_axes([0.74, 0.2, 0.045, 0.6])); cb.outline.set_linewidth(0.7); cb.set_label(r"$V/(E_{\mathrm{h}}/e)$", labelpad=2)
save(fig, f"{out}/H2O_potential.png")
