"""Helpers for the three-dimensional figures: surfaces with simple shading, drawn together so that they hide each other
correctly (used with drawing.py). The isosurfaces need scikit-image."""
from drawing import *

ELEV, AZIM = 22, -58                                                       # default point of view
PROBABILITY = LinearSegmentedColormap.from_list("coulomb6_probability", ["#FFFFFF", tint(CYAN, 0.45), CYAN, "#0A4A63"])


def panel(fig, x, y, w, h, lim, elev=ELEV, azim=AZIM, zoom=1.5):
    """3D axes without frame at (x, y), size w, h, all in inches from the lower left corner; lim: half width of the box."""
    W, H = fig.get_size_inches(); ax = fig.add_axes([x / W, y / H, w / W, h / H], projection="3d", computed_zorder=False)
    ax.set(xlim=(-lim, lim), ylim=(-lim, lim), zlim=(-lim, lim)); ax.set_box_aspect((1, 1, 1), zoom=zoom); ax.set_proj_type("ortho"); ax.view_init(elev, azim); ax.set_axis_off(); ax.patch.set_alpha(0)
    return ax


def label(fig, x, y, text, **kw):
    """Text at (x, y) in inches."""
    W, H = fig.get_size_inches(); return fig.text(x / W, y / H, text, **{**dict(ha="center", va="center", fontsize=8, linespacing=1.05), **kw})


def triad(fig, x, y, size=0.5, elev=ELEV, azim=AZIM, names="xyz"):
    """Directions of the axes, in a corner."""
    ax = panel(fig, x, y, size, size, 1.0, elev, azim, 1.0)
    for v, n in zip(np.eye(3), names):
        ax.plot(*zip((0, 0, 0), v), color=INK, ls="-", lw=0.8); ax.text(*(1.35 * v), f"${n}$", fontsize=8, ha="center", va="center")


def quads(X, Y, Z):
    """Faces of a parametric surface."""
    P = np.stack([X, Y, Z], -1); return np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3)


def centers(V):
    """Value at the center of each face, from the values on the grid."""
    return (V[:-1, :-1] + V[1:, :-1] + V[1:, 1:] + V[:-1, 1:]).ravel() / 4


def sphere(center=(0, 0, 0), r=1.0, n=40):
    t, p = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n)); return quads(center[0] + r * np.sin(t) * np.cos(p), center[1] + r * np.sin(t) * np.sin(p), center[2] + r * np.cos(t))


def stick(a, b, r=0.1, n=16):
    """Cylinder from a to b."""
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); v = np.cross(u, [1, 0, 0] if abs(u[0]) < 0.9 else [0, 1, 0]); v /= np.linalg.norm(v); w = np.cross(u, v)
    p, s = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, 12)); P = a + s[..., None] * (b - a) + r * (np.cos(p)[..., None] * v + np.sin(p)[..., None] * w); return quads(*np.moveaxis(P, -1, 0))


def iso(F, value, lim):
    """Surface F = value of a function on a cubic grid (indexing='ij') from -lim to lim."""
    from skimage.measure import marching_cubes
    if not F.min() < value < F.max():
        return np.zeros((0, 4, 3))
    v, f, *_ = marching_cubes(F, value); t = v[f] * (2 * lim / (F.shape[0] - 1)) - lim; return np.concatenate([t, t[:, 2:]], 1)


def scene(ax, *parts):
    """Draw surfaces that hide each other correctly. Each part: (faces, color or one color per face, opacity, shaded).
    Every part is painted on a pixel grid with its depth (transparent ones as a back and a front layer); then the layers are combined pixel by pixel."""
    from mpl_toolkits.mplot3d import proj3d
    fig = ax.figure; ax.apply_aspect(); e, a = np.radians(ax.elev), np.radians(ax.azim)
    eye = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]); left = np.array([np.sin(a), -np.cos(a), 0]); light = eye + 0.5 * left + 0.7 * np.cross(eye, -left); light /= np.linalg.norm(light)
    box = ax.get_position(); W, H = fig.get_size_inches(); k = 2 * plt.rcParams["savefig.dpi"]; nx, ny = 2 * round(box.width * W * k / 2), 2 * round(box.height * H * k / 2)      # twice the final resolution
    inv = fig.transFigure.inverted(); to_pixels = lambda P: (inv.transform(ax.transData.transform(np.column_stack(proj3d.proj_transform(*P.T, ax.get_proj())[:2]))) - (box.x0, box.y0)) / (box.width, box.height) * (nx, ny)
    layers = []
    for faces, color, alpha, shaded in parts:
        if not len(faces):
            continue
        c = np.array(color, float)[:, :3] if np.ndim(color) == 2 else np.tile(to_rgb(color), (len(faces), 1))
        n = np.cross(faces[:, 2] - faces[:, 0], faces[:, 3] - faces[:, 1]); flat = np.linalg.norm(n, axis=1) < 1e-14; n[flat] = np.cross(faces[flat, 1] - faces[flat, 0], faces[flat, 2] - faces[flat, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30; front = n @ eye > 0
        if shaded:
            d = np.clip((n * np.where(front, 1, -1)[:, None]) @ light, 0, 1)[:, None]; c = np.clip(c * (0.62 + 0.42 * d), 0, 1); c = c + (1 - c) * 0.35 * d**12
        for side in ([front, ~front] if alpha < 1 and shaded else [np.ones(len(faces), bool)]):
            if side.any():
                q = faces[side]; xy = to_pixels(q.reshape(-1, 3)).reshape(-1, 4, 2); size = np.linalg.norm(xy[:, 2] - xy[:, 0], axis=1) + np.linalg.norm(xy[:, 3] - xy[:, 1], axis=1); m = int(np.ceil(np.percentile(size, 99.5) * 0.9)) + 2
                u, v = (g.ravel() for g in np.meshgrid(*[np.linspace(0, 1, m)] * 2)); w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v])                                      # points inside each face
                p = np.floor(np.einsum("fcx,cs->fsx", xy, w)).astype(int).reshape(-1, 2); z = np.einsum("fc,cs->fs", q @ eye, w).ravel(); f = np.repeat(np.arange(len(q)), m * m)
                ok = (p[:, 0] >= 0) & (p[:, 0] < nx) & (p[:, 1] >= 0) & (p[:, 1] < ny); idx = p[ok, 1] * nx + p[ok, 0]; order = np.argsort(z[ok], kind="stable"); depth = np.full(nx * ny, -np.inf); rgb = np.zeros((nx * ny, 3))
                depth[idx[order]] = z[ok][order]; rgb[idx[order]] = c[side][f[ok][order]]; layers.append((depth, rgb, alpha))
    D = np.stack([l[0] for l in layers]); order = np.argsort(D, axis=0); rgb, cover = np.zeros((nx * ny, 3)), np.zeros(nx * ny); C, A, at = np.stack([l[1] for l in layers]), np.array([l[2] for l in layers]), np.arange(nx * ny)
    for j in range(len(layers)):                                           # from the back to the front
        o = order[j]; al = np.where(np.isfinite(D[o, at]), A[o], 0.0); rgb = rgb * (1 - al)[:, None] + C[o, at] * al[:, None]; cover = cover * (1 - al) + al
    img = np.column_stack([rgb, cover]).reshape(ny // 2, 2, nx // 2, 2, 4).mean((1, 3)); img[..., :3] /= np.maximum(img[..., 3:], 1e-9)
    im = fig.add_axes(box, zorder=ax.get_zorder() - 1); im.imshow(np.clip(img, 0, 1), origin="lower", aspect="auto", interpolation="none"); im.axis("off"); im.patch.set_alpha(0)
