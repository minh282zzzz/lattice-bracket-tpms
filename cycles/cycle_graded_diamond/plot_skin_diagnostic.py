import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

DIAG = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_fillet_diagnostic.json'
OUT_PNG = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\fig_skin_poor_tets_and_fillets.png'

d = json.load(open(DIAG, 'r'))
matches = d['poor_tets_matches']

outer_x = [m['xyz'][0] for m in matches if m['zone'] == 'outer_y_ge_18']
outer_y = [m['xyz'][1] for m in matches if m['zone'] == 'outer_y_ge_18']
outer_z = [m['xyz'][2] for m in matches if m['zone'] == 'outer_y_ge_18']

inner_x = [m['xyz'][0] for m in matches if m['zone'] == 'inner_y_3_to_8']
inner_y = [m['xyz'][1] for m in matches if m['zone'] == 'inner_y_3_to_8']
inner_z = [m['xyz'][2] for m in matches if m['zone'] == 'inner_y_3_to_8']

def_x = [f['point_on'][0] for f in d['defillet_r03_faces'] if f['point_on'][1] >= 0]
def_y = [f['point_on'][1] for f in d['defillet_r03_faces'] if f['point_on'][1] >= 0]
def_z = [f['point_on'][2] for f in d['defillet_r03_faces'] if f['point_on'][1] >= 0]

sf_x = [f['point_on'][0] for f in d['small_faces_lt_2mm2'] if f['point_on'][1] >= 0]
sf_y = [f['point_on'][1] for f in d['small_faces_lt_2mm2'] if f['point_on'][1] >= 0]
sf_z = [f['point_on'][2] for f in d['small_faces_lt_2mm2'] if f['point_on'][1] >= 0]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.4), dpi=180)
fig.patch.set_facecolor('#F8F9FB')

# Panel 1: x-z elevation (half-skin y >= 0, 48 poor tets)
ax1.set_facecolor('#FFFFFF')
box_b = patches.Rectangle((100, 22), 21, 53, linewidth=1.3, edgecolor='#D97706', facecolor='#FEF3C7', alpha=0.45, label='Arm-root box B (x:[100,121], z:[22,75])')
ax1.add_patch(box_b)
ax1.axvspan(3.5, 15.5, color='#E0E7FF', alpha=0.35, label='Bolt-hole ±6 mm box bands')
ax1.axvspan(41.5, 53.5, color='#E0E7FF', alpha=0.35)
ax1.axhline(20.0, color='#6366F1', linestyle='--', linewidth=1.0, label='Partition z = 20 mm')

ax1.scatter(outer_x, outer_z, c='#B91C1C', s=42, marker='o', edgecolors='white', linewidths=0.6, zorder=4,
            label=f'Outer wall / upper R0.25 strip (y≥18, n={len(outer_x)})')
ax1.scatter(inner_x, inner_z, c='#0284C7', s=48, marker='^', edgecolors='white', linewidths=0.6, zorder=4,
            label=f'Inner cavity / bore fillets (y∈[3,8], n={len(inner_x)})')
ax1.scatter(def_x, def_z, c='#F59E0B', s=75, marker='D', alpha=0.85, edgecolors='#78350F', linewidths=0.7, zorder=3,
            label='R0.25 side/arm fillet faces (y≥0)')
ax1.scatter(sf_x, sf_z, c='#10B981', s=75, marker='s', edgecolors='#064E3B', linewidths=0.7, zorder=5,
            label='Small CAD facets <2 mm² (incl. mixed R0.25/6/6.25)')

ax1.annotate('Upper-arm curved R12.25/R12.5\n& R6/R6.25 fillet cluster', xy=(99.8, 84.7), xytext=(56, 84),
             arrowprops=dict(arrowstyle='->', color='#7F1D1D', lw=1.0), fontsize=8.3, color='#7F1D1D', fontweight='bold')
ax1.annotate('Inner pocket sliver\n(x≈104–106, z≈25–33)', xy=(105.1, 30.1), xytext=(68, 25),
             arrowprops=dict(arrowstyle='->', color='#0369A1', lw=1.0), fontsize=8.3, color='#0369A1', fontweight='bold')

ax1.set_title('Side Elevation (x–z): 48 Half-Skin Poor Tets vs. Fillet Features', fontsize=10.5, fontweight='bold', color='#142A4F', pad=8)
ax1.set_xlabel('x (mm)', fontsize=9.5, color='#1F2937')
ax1.set_ylabel('z (mm)', fontsize=9.5, color='#1F2937')
ax1.set_xlim(25, 128)
ax1.set_ylim(0, 94)
ax1.grid(True, linestyle=':', alpha=0.5)
ax1.legend(loc='lower left', fontsize=7.2, framealpha=0.95)

# Panel 2: x-y top plan view (showing y = 18.75..19.00 strip and bolt-hole boxes)
ax2.set_facecolor('#FFFFFF')
ax2.axhspan(18.75, 19.05, color='#FEE2E2', alpha=0.75, label='0.25 mm outer bevel strip (y = 18.75–19.00)')
ax2.axhline(17.0, color='#64748B', linestyle='-.', linewidth=1.0, label='Inner cavity wall y = 17.0 mm')
ax2.axhline(19.0, color='#991B1B', linestyle='-', linewidth=1.1, label='Outer bracket face y = 19.0 mm')
for yb in [3.5, 15.5]:
    ax2.axhline(yb, color='#6366F1', linestyle='--', linewidth=0.9)
for xb in [41.5, 53.5]:
    ax2.axvline(xb, color='#6366F1', linestyle='--', linewidth=0.9)
ax2.plot([], [], color='#6366F1', linestyle='--', linewidth=0.9, label='Bolt-hole ±6 mm partition planes')

ax2.scatter(outer_x, outer_y, c='#B91C1C', s=42, marker='o', edgecolors='white', linewidths=0.6, zorder=4)
ax2.scatter(inner_x, inner_y, c='#0284C7', s=48, marker='^', edgecolors='white', linewidths=0.6, zorder=4)
ax2.scatter(sf_x, sf_y, c='#10B981', s=75, marker='s', edgecolors='#064E3B', linewidths=0.7, zorder=5)

ax2.annotate('35/48 (72.9%) trapped in\ny = 18.47–18.93 mm strip', xy=(93.8, 18.89), xytext=(65, 13.0),
             arrowprops=dict(arrowstyle='->', color='#7F1D1D', lw=1.0), fontsize=8.3, color='#7F1D1D', fontweight='bold')
ax2.annotate('13/48 (27.1%) near\nR4 / cavity facets', xy=(104.0, 7.5), xytext=(62, 6.2),
             arrowprops=dict(arrowstyle='->', color='#0369A1', lw=1.0), fontsize=8.5, color='#0369A1', fontweight='bold')

ax2.set_title('Plan View (x–y, y ≥ 0 Half-Skin): Strip Clustering & Partition Clearance', fontsize=10.5, fontweight='bold', color='#142A4F', pad=8)
ax2.set_xlabel('x (mm)', fontsize=9.5, color='#1F2937')
ax2.set_ylabel('y (mm)', fontsize=9.5, color='#1F2937')
ax2.set_xlim(25, 128)
ax2.set_ylim(0, 20.5)
ax2.grid(True, linestyle=':', alpha=0.5)
ax2.legend(loc='lower left', fontsize=7.6, framealpha=0.92)

plt.tight_layout(pad=1.4)
plt.savefig(OUT_PNG, dpi=180)
print('Saved', OUT_PNG)
