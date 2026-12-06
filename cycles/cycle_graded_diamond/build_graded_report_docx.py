# -*- coding: utf-8 -*-
r"""Build formatted Word report GRADED_DIAMOND_CYCLE_REPORT.docx with all verified metrics and embedded figures."""
import json
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

DIR = Path(r"D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond")
RES = json.loads((DIR / "graded_diamond_results.json").read_text(encoding="utf-8"))
MQ = json.loads((DIR / "skin_mesh_clean" / "mesh_quality_metrics.json").read_text(encoding="utf-8"))
OUT_DOCX = DIR / "GRADED_DIAMOND_CYCLE_REPORT.docx"

NAVY = RGBColor(0x14, 0x2A, 0x4F)
TEAL = RGBColor(0x0D, 0x74, 0x90)
DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)


def shade(cell, hex_c):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_c}"/>'))


def margins(cell, top=65, bot=65, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for k, v in [("top", top), ("bottom", bot), ("left", left), ("right", right)]:
        n = OxmlElement(f"w:{k}")
        n.set(qn("w:w"), str(v))
        n.set(qn("w:type"), "dxa")
        tcMar.append(n)
    tcPr.append(tcMar)


def borders(tbl):
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="142A4F"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="142A4F"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))


def add_h(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="0D7490"/></w:pBdr>'))
    r = p.add_run(text)
    r.bold = True; r.font.name = "Calibri"; r.font.size = Pt(13); r.font.color.rgb = NAVY


def add_p(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True; rb.font.name = "Calibri"; rb.font.size = Pt(10.5); rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"; r.font.size = Pt(10.5); r.font.color.rgb = DARK
    return p


def add_tbl(doc, rows, col_widths_in, aligns=None, highlight_row=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    for ri, row in enumerate(rows):
        trPr = t.rows[ri]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if ri < len(rows) - 1:
            for c in t.rows[ri].cells:
                pass
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci)
            cell.width = Inches(col_widths_in[ci])
            margins(cell)
            if ri == 0:
                shade(cell, "142A4F")
            elif highlight_row is not None and ri == highlight_row:
                shade(cell, "E0F2FE")
            elif ri % 2 == 0:
                shade(cell, "F8FAFC")
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if ri < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            al = aligns[ci] if aligns else "l"
            p.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}[al]
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.5)
            r.bold = (ri == 0) or (highlight_row is not None and ri == highlight_row)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if ri == 0 else DARK
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4)


def add_fig(doc, path, caption, width_in=6.4):
    assert path.exists(), f"Missing {path}"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(str(path), width=Inches(width_in))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(8)
    rc = cp.add_run(caption)
    rc.italic = True; rc.font.name = "Calibri"; rc.font.size = Pt(9.2); rc.font.color.rgb = MUTED


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27); sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.65); sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.70); sec.right_margin = Inches(0.70)

    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rf = fp.add_run("Standalone Follow-Up Cycle: Graded Diamond (L = 10 mm, h = 0.45 mm)  |  Page ")
    rf.font.name = "Calibri"; rf.font.size = Pt(9); rf.font.color.rgb = MUTED
    fp._p.append(parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w")))

    # Banner
    ban = doc.add_table(rows=1, cols=1)
    ban.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0 = ban.cell(0, 0); c0.width = Inches(6.87)
    shade(c0, "142A4F"); margins(c0, top=140, bot=140, left=160, right=160)
    p0 = c0.paragraphs[0]; p0.paragraph_format.space_after = Pt(3)
    r0 = p0.add_run("Standalone Cycle Report — Clean Symmetric Skin & Graded Explicit Diamond Lattice")
    r0.bold = True; r0.font.name = "Calibri"; r0.font.size = Pt(14.5); r0.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    p1 = c0.add_paragraph(); p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(
        f"Unit cell L = {RES['cell_mm']:.1f} mm  |  Grading ρ ∈ [{RES['rho_base']:.2f}, {RES['rho_hot']:.2f}]  |  "
        f"h = {RES['h_mm']:.2f} mm C3D8 + Clean Split C3D10 Skin  |  Solve: 1m 58s (D: free > 101 GB)"
    )
    r1.font.name = "Calibri"; r1.font.size = Pt(9.8); r1.font.color.rgb = RGBColor(0x67, 0xE8, 0xF9)

    add_h(doc, "1. Executive Summary & Comparison Against Thesis Baselines")
    add_p(doc,
        "This standalone follow-up cycle (kept separate from the frozen 99-page thesis) evaluates an upgraded "
        "mirror-symmetric skin mesh (skin_mesh_clean, suppressing mixed-radius R0.25 upper-face fillets and refining "
        "bolt/bore circles to 32 seeds ≤ 0.6 mm) paired with a smoothly graded explicit Diamond C3D8 lattice "
        "(L = 10.0 mm, ρ_base = 0.20, ρ_mid = 0.24, ρ_hot = 0.36, 2.0 mm cosine blend). Using split SKIN-1 and LATTICE-1 "
        "parts enables independent visibility of the outer shell and internal graded core."
    )
    add_tbl(doc, [
        ["Design", "Mass (kg)", "k (N/mm)", "k/m", "Skin SF_raw / p99.9", "Lat. SF_raw", "Lat. SF_p999", "Lat. <1.5"],
        ["Fusion M6 (Solid TO)", "0.2443", "–", "–", "1.516 / –", "–", "–", "0"],
        ["Stage 1 Best C6b", "0.2864", "7,946", "27,744", "1.277 / 2.499", "1.670 (homog.)", "1.670 (homog.)", "0"],
        ["C8 Diamond (h=0.45 unif.)", "0.2731", "6,898", "25,258", "1.726 / 1.982", "1.228 (719 MPa)", "1.627 (542 MPa)", "77"],
        ["C8 Diamond (h=0.35 unif.)", "0.2736", "6,975", "25,493", "1.740 / 2.011", "1.265 (697 MPa)", "1.720 (513 MPa)", "60"],
        [
            "Graded Dia. (L=10, h=0.45)",
            f"{RES['mass_full_kg']:.4f}",
            f"{RES['stiffness_N_per_mm']:,.0f}",
            f"{RES['specific_stiffness_N_per_mm_kg']:,.0f}",
            f"{RES['skin']['SF_raw']:.3f} / {RES['skin']['SF_p999']:.3f}",
            f"{RES['lattice']['SF_raw']:.3f} ({RES['lattice']['max_vm']:.0f} MPa)",
            f"{RES['lattice']['SF_p999']:.3f} ({RES['lattice']['p999_vm']:.0f} MPa)",
            str(RES['lattice']['elements_SF_lt_1_5']),
        ],
    ], [1.45, 0.68, 0.68, 0.65, 1.05, 0.92, 0.92, 0.52], aligns=["l", "r", "r", "r", "c", "r", "r", "r"], highlight_row=5)

    add_fig(doc, DIR / "figures" / "fig_graded_vs_c8.png",
            "Figure 1 – Graded Explicit Diamond (L = 10 mm, ρ ∈ [0.20, 0.36], h = 0.45 mm) vs. Uniform C8, C6b, and Fusion M6.", 6.3)

    add_h(doc, "2. Clean Skin Mesh & Nemade–Shikalgar (2020) Quality Audit")
    add_p(doc,
        "Read-only CAD diagnostics showed 35 of 48 distorted C8 skin tets sat inside 0.25 mm outer bevels around curved "
        "upper-arm arcs and 2 skipped mixed-radius faces [0.25, 6.0, 6.25]. Extending build_skin_mesh_clean.py to ignore "
        "long boundary edges on all faces containing R ≤ 0.30 mm arcs raised de-filleted faces from 16 to 27 and cut poor "
        "CAE tets from 96 → 52 (−45.8 %) and Abaqus .dat distorted elements from 48 → 38 (−20.8 %)."
    )
    sc = MQ["clean_skin_mesh_clean"]
    sb = MQ["baseline_skin_mesh_part"]
    add_tbl(doc, [
        ["Quality Metric (Nemade & Shikalgar, 2020)", "C8 skin_mesh_part", "New skin_mesh_clean", "LATTICE-1 (C3D8)"],
        ["C3D10 Elements / Negative Jacobians", f"{sb['elements']:,} / 0", f"{sc['elements']:,} / 0", f"{RES['lattice']['element_count']:,} C3D8 / 0"],
        ["Element Quality Q (mean / p01 / > 0.50)", f"{sb['element_quality']['mean']:.4f} / {sb['element_quality']['p01']:.4f} / {sb['element_quality']['pct_gt_0_50']:.2f}%", f"{sc['element_quality']['mean']:.4f} / {sc['element_quality']['p01']:.4f} / {sc['element_quality']['pct_gt_0_50']:.2f}%", "1.000 (ideal)"],
        ["Aspect Ratio (mean / p99 / < 3.0)", f"{sb['aspect_ratio']['mean']:.3f} / {sb['aspect_ratio']['p99']:.3f} / {sb['aspect_ratio']['pct_lt_3_0']:.2f}%", f"{sc['aspect_ratio']['mean']:.3f} / {sc['aspect_ratio']['p99']:.3f} / {sc['aspect_ratio']['pct_lt_3_0']:.2f}%", "1.000 (ideal)"],
        ["4-GP Jacobian Ratio (mean / p99 / max / < 2.0)", f"{sb['jacobian_ratio']['mean']:.4f} / {sb['jacobian_ratio']['p99']:.3f} / {sb['jacobian_ratio']['max']:.3f} / {sb['jacobian_ratio']['pct_lt_2_0']:.2f}%", f"{sc['jacobian_ratio']['mean']:.4f} / {sc['jacobian_ratio']['p99']:.3f} / {sc['jacobian_ratio']['max']:.3f} / {sc['jacobian_ratio']['pct_lt_2_0']:.2f}%", "1.000 (ideal)"],
        ["Poor Tets (CAE) / Abaqus .dat Distorted", "96 / 48", "52 / 38", "0 / 0"],
    ], [2.25, 1.65, 1.75, 1.22], aligns=["l", "r", "r", "r"])

    add_fig(doc, DIR / "fig_skin_poor_tets_and_fillets.png",
            "Figure 2 – Spatial root-cause map of C8's 48 half-skin poor tetrahedra vs. upper-arm curved fillet features.", 6.3)
    add_fig(doc, DIR / "figures" / "fig_skin_mesh_quality_histograms.png",
            "Figure 3 – Skin C3D10 Element Quality, Aspect Ratio, and 4-GP Jacobian Ratio histograms (Nemade & Shikalgar, 2020 criteria).", 6.3)

    add_h(doc, "3. Split-Part FEA Results, Grading Physics & Zone Stresses")
    add_p(doc,
        "During dry-run calibration, L = 9.5 mm / ρ_base = 0.18 dropped 2.54 % isolated islands (> 2 % limit) because w ≈ 0.457 mm "
        "barely spanned 1 voxel at h = 0.45 mm. Shifting to L = 10.0 mm, ρ ∈ [0.20, 0.36] yielded only 0.304 % dropped islands "
        "(151,357 kept voxels, w = 0.534 mm base, 0.641 mm mid-arm ≥ 0.635 mm LPBF limit, 0.961 mm hot box B) and exact static "
        "reaction equilibrium ΣRF = (−4,000, 0, +4,000) N (0.000000 balance error)."
    )
    z = RES["lattice"]["zones"]
    add_tbl(doc, [
        ["Region / Instance", "Elements", "Mean vM (MPa)", "p99.9 vM (MPa)", "Max vM (MPa)", "SF_p999", "SF_raw"],
        ["SKIN-1 (C3D10 outer shell)", f"{RES['skin']['element_count']:,}", f"{RES['skin']['mean_vm']:.1f}", f"{RES['skin']['p999_vm']:.1f}", f"{RES['skin']['max_vm']:.1f}", f"{RES['skin']['SF_p999']:.3f}", f"{RES['skin']['SF_raw']:.3f}"],
        ["LATTICE-1 Hot Box B (ρ=0.36)", f"{z['hot_boxB']['voxels']:,}", f"{z['hot_boxB']['mean_vm']:.1f}", f"{z['hot_boxB']['p999_vm']:.1f}", f"{z['hot_boxB']['max_vm']:.1f}", f"{z['hot_boxB']['SF_p999']:.3f}", "1.777"],
        ["LATTICE-1 Mid-Arm (ρ=0.24)", f"{z['mid_arm']['voxels']:,}", f"{z['mid_arm']['mean_vm']:.1f}", f"{z['mid_arm']['p999_vm']:.1f}", f"{z['mid_arm']['max_vm']:.1f}", f"{z['mid_arm']['SF_p999']:.3f}", "1.821"],
        ["LATTICE-1 Base Block (ρ=0.20)", f"{z['base_block']['voxels']:,}", f"{z['base_block']['mean_vm']:.2f}", f"{z['base_block']['p999_vm']:.1f}", f"{z['base_block']['max_vm']:.1f}", f"{z['base_block']['SF_p999']:.3f}", "2.500"],
        ["Whole LATTICE-1 (C3D8)", f"{RES['lattice']['element_count']:,}", f"{RES['lattice']['mean_vm']:.1f}", f"{RES['lattice']['p999_vm']:.1f}", f"{RES['lattice']['max_vm']:.1f}", f"{RES['lattice']['SF_p999']:.3f}", f"{RES['lattice']['SF_raw']:.3f}"],
    ], [1.95, 0.85, 0.85, 0.85, 0.85, 0.76, 0.76], aligns=["l", "r", "r", "r", "r", "r", "r"], highlight_row=5)

    add_fig(doc, DIR / "figures" / "graded_diamond_mises_whole_iso.png",
            "Figure 4 – Assembled split model (SKIN-1 + LATTICE-1): von Mises contour (scale capped at skin p99.9 = 399.6 MPa; IP max 496.6 MPa).", 5.6)
    add_fig(doc, DIR / "figures" / "graded_diamond_mises_skin_iso.png",
            "Figure 5 – Exterior SKIN-1 isolated view: max IP von Mises 483.6 MPa (SF_raw = 1.825, SF_p999 = 2.209).", 5.6)
    add_fig(doc, DIR / "figures" / "graded_diamond_mises_lattice_iso.png",
            "Figure 6 – Internal LATTICE-1 isolated isometric view (skin hidden): graded Diamond infill showing zero voxels below SF = 1.65.", 5.6)
    add_fig(doc, DIR / "figures" / "graded_diamond_mises_lattice_side.png",
            "Figure 7 – Internal LATTICE-1 side elevation (y = +0 view): denser ρ = 0.36 arm-root bend (left) vs. ρ = 0.20 base block (right, mean 4.89 MPa).", 5.6)
    add_fig(doc, DIR / "figures" / "graded_diamond_mesh_iso.png",
            "Figure 8 – Assembled undeformed split mesh (204,778 symmetric C3D10 skin tets + 151,357 C3D8 Diamond voxels).", 5.6)

    doc.save(str(OUT_DOCX))
    print("Saved", OUT_DOCX, "| bytes:", OUT_DOCX.stat().st_size)


if __name__ == "__main__":
    main()
