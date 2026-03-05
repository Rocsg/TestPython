import math
import matplotlib.pyplot as plt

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
        "FS":  {"Yield": ms(0, 7),   "Height": ms(5, 1),  "Width": ms(21, 4),  "Money": ms(1, 3)},
        "NFS": {"Yield": ms(23, 4),  "Height": ms(18, 0), "Width": ms(6, 2),   "Money": ms(-1, 3)},
    },
}

# -----------------------------
# Reorder traits based on magnitude of (mean(FS) - mean(NFS)) across treatments.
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

# Sort ascending: Smallest diff will be at x=0, Largest at x=N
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

# Patch "std" sous forme de capsule
alpha_val = 0.12
# Épaisseur du trait "capsule" (en points) - plus large car vertical ? non, similaire.
std_lw = 20 # un peu plus large car les bar sont verticales

# -----------------------------
# Calcul des bornes Y globales pour avoir la meme echelle partout
# -----------------------------
ymin, ymax = None, None
for tt in treatments:
    for li in lights:
        for tr in traits:
            v = data[tt][li].get(tr) if data.get(tt) else None
            if v is None:
                continue
            lo = v["mean"] - v["std"]
            hi = v["mean"] + v["std"]
            ymin = lo if ymin is None else min(ymin, lo)
            ymax = hi if ymax is None else max(ymax, hi)

yr = ymax - ymin if (ymin is not None and ymax is not None) else 1.0
ymin -= 0.10 * yr
ymax += 0.10 * yr

# -----------------------------
# Drawing helper
# -----------------------------
def draw_std_capsule_vertical(ax, x, y_mean, s, color):
    """Trait épais arrondi vertical centré sur x, allant de y_mean-s à y_mean+s."""
    if s is None or not math.isfinite(s) or s <= 0:
        return
    # Capsule verticale
    ax.plot(
        [x, x], [y_mean - s, y_mean + s],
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
fig, axes = plt.subplots(1, 3, figsize=(14, 6), dpi=130, sharey=True)

for i, tt in enumerate(treatments):
    ax = axes[i]
    ax.set_title(tt, fontsize=14, fontweight='bold', pad=15)
    
    # Pour chaque trait, on dessine le dumbbell
    for x_idx, tr in enumerate(traits):
        # x position = x_idx (0, 1, 2, 3)
        v_fs = data[tt]["FS"].get(tr)
        v_nfs = data[tt]["NFS"].get(tr)
        
        # Link line
        if v_fs is not None and v_nfs is not None:
            ax.plot([x_idx, x_idx], [v_fs["mean"], v_nfs["mean"]], color="black", lw=line_lw, zorder=3)
        
        # FS
        if v_fs is not None:
            draw_std_capsule_vertical(ax, x_idx, v_fs["mean"], v_fs["std"], c_fs)
            draw_point(ax, x_idx, v_fs["mean"], c_fs)
            
        # NFS
        if v_nfs is not None:
            draw_std_capsule_vertical(ax, x_idx, v_nfs["mean"], v_nfs["std"], c_nfs)
            draw_point(ax, x_idx, v_nfs["mean"], c_nfs)

    # Axe X : noms des traits
    ax.set_xticks(range(len(traits)))
    ax.set_xticklabels(traits, fontsize=11, rotation=0)

    # Grid background
    ax.grid(axis='y', alpha=0.3, ls='--', zorder=0)
    
    # Axe Y limits
    ax.set_ylim(ymin, ymax)
    
    # Ligne horizontale à 0
    ax.axhline(0, color="black", lw=1.0, alpha=0.25, zorder=0)

# Legend sur le premier subplot (ou global)
# On fabrique deux "faux" points pour la légende
axes[0].scatter([], [], s=marker_size, c=[c_fs],  edgecolors=edge_c, linewidths=1.1, label="FS")
axes[0].scatter([], [], s=marker_size, c=[c_nfs], edgecolors=edge_c, linewidths=1.1, label="NFS")
axes[0].legend(loc="upper left", frameon=True)

axes[0].set_ylabel("Standardized Value", fontsize=12)

plt.tight_layout()
plt.show()
