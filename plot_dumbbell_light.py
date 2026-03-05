import math
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# -----------------------------
# Data (mean, std) by trait/treatment/light
# -----------------------------
traits = ["Yield", "Height", "Width", "Money"]
treatments = ["East", "West", "Central"]
lights = ["FS", "NFS"]

# Helper for compact entry
def ms(m, s):
    return {"mean": float(m), "std": float(s)}

data = {
    "East": {
        "FS":  {"Yield": ms(12, 2),  "Height": ms(20, 3),  "Width": ms(-4, 1), "Money": ms(1, 3)},
        "NFS": {"Yield": ms(4, 1),   "Height": ms(8, 2),   "Width": ms(-2, 3),  "Money": ms(-6, 4)},
    },
    "West": {
        "FS":  {"Yield": ms(-8, 1), "Height": ms(-2, 1), "Width": ms(23, 4), "Money": ms(13, 1)},
        "NFS": {"Yield": ms(7, 2),   "Height": ms(6, 2),   "Width": ms(7, 6),   "Money": ms(3, 5)},
    },
    "Central": {
        "FS":  {"Yield": ms(0, 7),   "Height": ms(5, 1),  "Width": ms(21, 4),  "Money": ms(1, 3)},  # manquant
        "NFS": {"Yield": ms(23, 4),  "Height": ms(18, 0), "Width": ms(6, 2),   "Money": ms(-1, 3)},
    },
}

# -----------------------------
# Reorder traits based on magnitude of (mean(FS) - mean(NFS)) across treatments.
# Smallest diff at bottom, largest at top.
# -----------------------------
trait_diffs = []
for tr in traits:
    fs_vals = []
    nfs_vals = []
    for tt in treatments:
        d_fs = data.get(tt, {}).get("FS", {}).get(tr)
        d_nfs = data.get(tt, {}).get("NFS", {}).get(tr)
        if d_fs: fs_vals.append(d_fs["mean"])
        if d_nfs: nfs_vals.append(d_nfs["mean"])
    
    diff = 0.0
    if fs_vals and nfs_vals:
        avg_fs = sum(fs_vals)/len(fs_vals)
        avg_nfs = sum(nfs_vals)/len(nfs_vals)
        diff = abs(avg_fs - avg_nfs)
    trait_diffs.append((tr, diff))

# Sort ascending: Smallest diff -> Bottom
trait_diffs.sort(key=lambda x: x[1])

print("Computed differences (|Avg FS - Avg NFS|):")
for t, d in trait_diffs:
    print(f"  {t}: {d:.2f}")

traits = [t for t, d in trait_diffs]

# -----------------------------
# Style
# -----------------------------
c_fs  = "#0B3D91"   # bleu sombre
c_nfs = "#8B1E1E"   # rouge sombre
edge_c = "black"

marker_size = 90
line_lw = 2.2

# Patch "std" sous forme de capsule (ligne épaisse arrondie)
# alpha faible
alpha_val = 0.12
# Épaisseur du trait "capsule" (en points)
std_lw = 14

# -----------------------------
# Layout en 4 blocs verticaux
# -----------------------------
# On crée des positions y: 3 lignes par trait (East/West/Central), avec un espace entre blocs.
block_gap = 1.2
row_gap = 1.0

ypos = {}  # (trait, treatment) -> y
y = 0.0
for tr in traits:
    for i, tt in enumerate(treatments):
        ypos[(tr, tt)] = y
        y += row_gap
    y += block_gap

# Bornes x automatiques (incluant mean ± std)
xmin, xmax = None, None
for tt in treatments:
    for li in lights:
        for tr in traits:
            v = data[tt][li].get(tr) if data.get(tt) else None
            if v is None:
                continue
            lo = v["mean"] - v["std"]
            hi = v["mean"] + v["std"]
            xmin = lo if xmin is None else min(xmin, lo)
            xmax = hi if xmax is None else max(xmax, hi)

# marge
xr = xmax - xmin if (xmin is not None and xmax is not None) else 1.0
xmin -= 0.10 * xr
xmax += 0.25 * xr  # un peu plus à droite pour les labels

# -----------------------------
# Drawing helpers
# -----------------------------
def draw_std_patch(ax, x, s, y, color):
    """Trait épais arrondi centré sur x à la hauteur y (transparent)."""
    if s is None or not math.isfinite(s) or s <= 0:
        return
    # Capsule via simple ligne épaisse avec bouts ronds
    ax.plot(
        [x - s, x + s], [y, y],
        color=color,
        alpha=alpha_val,
        lw=std_lw,
        solid_capstyle="round",
        zorder=1
    )

def draw_point(ax, x, y, color):
    ax.scatter([x], [y], s=marker_size, c=[color], edgecolors=edge_c, linewidths=1.1, zorder=4)

# -----------------------------
# Plot
# -----------------------------
fig, ax = plt.subplots(figsize=(10.5, 7.5), dpi=130)

# Tracer chaque ligne dumbbell: par (trait, treatment) on relie FS et NFS
for tr in traits:
    for tt in treatments:
        y = ypos[(tr, tt)]
        v_fs = data[tt]["FS"].get(tr)
        v_nfs = data[tt]["NFS"].get(tr)

        # Si une des deux valeurs manque, on trace ce qu'on peut (sans trait de liaison)
        if v_fs is not None:
            draw_std_patch(ax, v_fs["mean"], v_fs["std"], y, c_fs)
        if v_nfs is not None:
            draw_std_patch(ax, v_nfs["mean"], v_nfs["std"], y, c_nfs)

        if v_fs is not None and v_nfs is not None:
            ax.plot([v_fs["mean"], v_nfs["mean"]], [y, y], color="black", lw=line_lw, zorder=3)

        if v_fs is not None:
            draw_point(ax, v_fs["mean"], y, c_fs)
        if v_nfs is not None:
            draw_point(ax, v_nfs["mean"], y, c_nfs)

# Ligne verticale x=0 (optionnel, utile si valeurs centrées)
ax.axvline(0, color="black", lw=1.0, alpha=0.25, zorder=0)

# Y ticks: on met uniquement les traitements (petit), et on ajoute le trait à droite
ax.set_yticks([ypos[(tr, tt)] for tr in traits for tt in treatments])
ax.set_yticklabels([tt for tr in traits for tt in treatments], fontsize=9)

# Séparateurs entre blocs
for tr in traits[:-1]:
    y_last = ypos[(tr, treatments[-1])]
    y_next_first = ypos[(traits[traits.index(tr) + 1], treatments[0])]
    y_sep = (y_last + y_next_first) / 2.0
    ax.hlines(y_sep, xmin, xmax, color="black", lw=0.8, alpha=0.15, zorder=0)

# Labels à droite: Trait (grand) + "East/West/Central" (petit)
label_x = xmax - 0.02 * (xmax - xmin)
trait_dx = 0.12 * (xmax - xmin)  # Shift trait name right

for tr in traits:
    ys = [ypos[(tr, tt)] for tt in treatments]
    y_mid = sum(ys) / len(ys)

    # Trait name shifted
    ax.text(label_x + trait_dx, y_mid, tr, va="center", ha="left", fontsize=12, fontweight='bold')
    # sous-labels par ligne
    for tt in treatments:
        y = ypos[(tr, tt)]
        ax.text(label_x, y, tt, va="center", ha="left", fontsize=8, alpha=0.75)

# Légende minimale (sans lib externe)
# On fabrique deux "faux" points
ax.scatter([], [], s=marker_size, c=[c_fs],  edgecolors=edge_c, linewidths=1.1, label="FS")
ax.scatter([], [], s=marker_size, c=[c_nfs], edgecolors=edge_c, linewidths=1.1, label="NFS")
ax.legend(loc="upper left", frameon=False)

# Axes
ax.set_xlim(xmin, xmax)
ax.set_xlabel("Value", fontsize=11)
ax.set_ylabel("Treatment (within each trait block)", fontsize=11)

# Esthétique générale
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", alpha=0.15)
ax.invert_yaxis()  # blocs de haut en bas (souvent plus lisible)

plt.tight_layout()
plt.show()
