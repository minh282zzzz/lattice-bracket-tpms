"""Regenerate crisp 300-DPI 02_pbc_anisotropy.png inside cycle_final_20261202/02_Figures/refs/
fixing the blank middle G13/Ez subplot present in the archived reference PNG.
Uses exact verified 3D PBC constants from Table D-2 (generate_rve_periodic.js).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs", "02_pbc_anisotropy.png")

families = ["Gyroid", "Diamond", "I-WP", "Schwarz-P"]
ez = [18833, 22184, 23718, 17247]
g13_ez = [0.44, 0.36, 0.30, 0.60]
zener_a = [1.16, 0.92, 0.74, 1.61]
colors = ["#2563EB", "#0F766E", "#7C3AED", "#D97706"]

fig, axes = plt.subplots(1, 3, figsize=(8.4, 3.1), dpi=300)
x = np.arange(len(families))
bar_w = 0.62

# Panel 1: E_z
bars0 = axes[0].bar(x, [v / 1000.0 for v in ez], width=bar_w, color=colors, edgecolor="#1E293B", linewidth=0.7)
axes[0].set_title(r"$E_z$ (GPa) at $\rho \approx 0.40$", fontsize=9.5, fontweight="bold")
axes[0].set_ylim(0, 28.5)
axes[0].set_ylabel("GPa", fontsize=8.5)
for b, v in zip(bars0, ez):
    axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{v/1000:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

# Panel 2: G13 / E_z
bars1 = axes[1].bar(x, g13_ez, width=bar_w, color=colors, edgecolor="#1E293B", linewidth=0.7)
axes[1].set_title(r"Shear Ratio $G_{13}/E_z$", fontsize=9.5, fontweight="bold")
axes[1].set_ylim(0, 0.74)
for b, v in zip(bars1, g13_ez):
    axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.016, f"{v:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

# Panel 3: Zener A
bars2 = axes[2].bar(x, zener_a, width=bar_w, color=colors, edgecolor="#1E293B", linewidth=0.7)
axes[2].axhline(1.0, color="#DC2626", linestyle="--", linewidth=1.1, label="Isotropic (A=1)")
axes[2].set_title(r"Zener Ratio $A$ ($1=$ isotropic)", fontsize=9.5, fontweight="bold")
axes[2].set_ylim(0, 1.92)
axes[2].legend(loc="upper left", fontsize=7.0, frameon=True, framealpha=0.9)
for b, v in zip(bars2, zener_a):
    axes[2].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.04, f"{v:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

for ax in axes:
    ax.set_xticks(x)
    ax.set_xticklabels(families, fontsize=8.0, rotation=16, ha="right")
    ax.tick_params(axis="y", labelsize=8.0)
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.tight_layout(pad=0.9)
fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("SAVED:", OUT)
