# LITERATURE FACTS: what each source really says

Checked against the local PDF text only (`07_References/*.pdf`, read 2026-12-09). If a source has no local PDF, it is marked `UNVERIFIED_NO_LOCAL_PDF` and nothing about it may be inferred from memory.

Each entry has three parts:
- **Does:** what the paper actually does.
- **Does NOT:** what must not be claimed about it.
- **Citable:** numbers and figures that may be cited, with the page or table they come from.

Status per claim in DACN v3: ✅ matches · ⚠️ partly / needs rewording · ❌ not supported by the paper.

**Numbering.** The PDF file prefixes (01…18) are the old reference numbers. DACN v3 renumbers them in bibitem order: tok=1, zhu=2, wegner=3, jia=4, hu=5, gairola=6, wang=7, zhang=8, asherloo=9, gu=10, hunady=11, noor=12, gibson=13, alketan=14, schoen=15, hill=16, hazanov=17, xia=18, abaqus=19, zener=20, grabcad=21, williams=22. Always use the **bib key**, not a number.

Batch 1 (this file): `tok2025`, `zhu2026`, `wegner2026`, `jia2024`, `gairola2025`, `zhang2027`, `hunady2026`, `gu2026`, `schoen1970`, plus Nemade 2020 (file 18). Batch 2 (done, below): `hu2022`, `wang2021`, `noor2026`. The following have **no local PDF**, so every claim about them is `UNVERIFIED_NO_LOCAL_PDF`: `asherloo2022`, `gibson1997`, `alketan2019`, `hill1963`, `hazanov1994`, `xia2003`, `zener1948`, `williams1952`, `abaqus2022`, `grabcad2022`.

---

## tok2025: Tok & Fedai, Sādhanā 50:139 (2025) (file 01)
- **Does:**
  - Topology optimisation of the GrabCAD aircraft-door bearing bracket in **Ansys 2019 R1**, keeping **30 % of the mass**.
  - Original material 15-5 PH (AMS5862), with three alternatives compared: Maraging steel, Ti6Al4V and 316L.
  - Mesh size 0.64 mm; 356,177 nodes and 208,221 elements.
  - ST-PLA FFF fit-check print; final LPBF part in **Maraging steel only** (EOS M290).
  - Design limits: minimum wall 1.143 mm and minimum feature 0.635 mm.
- **Does NOT:**
  - Use the word "SIMP" anywhere. Write "density-based TO in Ansys", not "SIMP".
  - Print a Ti-6Al-4V part.
  - Report a Ti-6Al-4V stress-contour figure. Figs. 5 and 10 are for Maraging steel.
- **Citable** (Table 6, Tables 1–2, Figs. 2–5 and 10):
  - Original volume 109.67 cm³.
  - Ti6Al4V: original 0.48586 kg, SF 1.1663, 754.5 MPa → after editing 0.20141 kg, SF 1.3201, 666.63 MPa. The raw TO result before editing was 0.15036 kg.
  - Maraging: original SF 1.4341 at 767.06 MPa → optimised SF 1.6421 at 669.86 MPa, 0.36373 kg.
  - "58.55 % reduction" in the abstract refers to the weight reduction.
  - Ti6Al4V material data (Table 1): E 113.8 GPa, ν 0.342, σ_y 880 MPa, ρ 4430 kg/m³.
- **DACN v3 claims:**
  - ✅ The numbers, material data, limits, Ansys 2019 R1, 0.64 mm mesh, 15-5 PH, and the Maraging labels on Figs. 5 and 10.
  - ⚠️ "SIMP density-based topology optimization" (EN line 409): the paper never names SIMP.

## zhu2026: Zhu et al., Eng. Sci. Technol. Int. J. 82:102510 (2026) (file 02)
- **Does:**
  - Builds hierarchically infilled metamaterials (HIM): a **P/I-WP primary lattice**, with small 1 mm D-, G- or P-type TPMS cells infilled into its low-stress regions (stress map from COMSOL).
  - Ti6Al4V by LPBF; quasi-static compression, FE analysis and thermal response.
  - Global volume fractions 28 % and 33 %.
- **Does NOT:**
  - Compare Diamond against other topologies as a stand-alone lattice. "Diamond" here is only the secondary infill inside a P/I-WP framework.
  - Test bending or brackets.
- **Citable:**
  - HIM-D-28 has the highest stiffness at 28 %: 4.15 GPa, +94.82 % vs PL-28.
  - At 28 % the yield strength is +72.6 % (abstract, best design).
  - At 33 % HIM-G-33 has the highest modulus. HIM-P-33 has the highest compressive strength.
- **DACN v3 claims:**
  - ⚠️ "Diamond infill gave the highest modulus (+94.8 % at 28 %)" (line 428). True only as "D-type secondary infill in a P/I-WP framework, at 28 %". At 33 % Gyroid wins.
  - ⚠️ Using Zhu to justify the Diamond ranking (line 448) is weak; Gairola is the right source for that.

## wegner2026: Wegner et al., Addit. Manuf. Lett. 18:100398 (2026) (file 03)
- **Does:**
  - Gyroid infill whose local density varies continuously through frequency modulation, at constant wall thickness, optimised by penalty-based SIMP.
  - FFF printing in PLA.
  - Penalty exponent found by fitting a power curve A·x^b to measured stiffness vs density.
- **Does NOT:**
  - Use metal or LPBF.
  - Use a homogenised continuum core in the sense of Jia or Hu (it does use SIMP densities).
- **Citable:**
  - Average stiffness improvement of 15.8 % at equal mass and print time.
- **DACN v3 claims:**
  - ✅ Line 426.
  - ⚠️ Line 458 groups it under "homogenized continuum cores": acceptable only as "SIMP density field mapped to lattice frequency".

## jia2024: Jia et al., Mater. Des. 245:113264 (2024) (file 04)
- **Does:**
  - Concurrent macro-topology and relative-density optimisation (homogenisation-based) of lattice-infilled structures.
  - Octree self-supporting boundary layers under the top shell.
  - Validated by three-point bending and full-scale FE.
- **Does NOT:**
  - Use Ti-6Al-4V or TPMS. The material is **AlSi10Mg** and the cells are SC/BCC strut cells.
- **Citable:**
  - Mass-specific stiffness +41.2 % and strength +112.1 % vs the uniformly infilled sample.
  - Gibson–Ashby-type law with coefficients fitted to data.
  - Parent material calibrated by tensile tests.
- **DACN v3 claims:**
  - ✅ Line 424.
  - ⚠️ Add "AlSi10Mg, strut cells" so the reader does not assume TPMS.

## gairola2025: Gairola & Jayaganthan, J. Manuf. Process. 139 (2025) (file 06)
- **Does:**
  - Compares skeletal and sheet TPMS (gyroid, diamond, Split-P) as infill for topology-optimised engine brackets A and B.
  - Specimens printed in PLA by FDM (Creality Ender 5 Plus), tested in compression and SENB.
  - Geometry built in nTopology 4.8.2.
- **Does NOT:**
  - Use metal.
  - Claim a Split-P ≤ 25 % result. No such statement was found.
- **Citable:**
  - The sheet-type Diamond is the best infill.
  - TO combined with functionally graded Diamond gives a weight reduction of 24.3 % (bracket A) and 52.5 % (bracket B).
  - STL triangle counts reach 1,052,412 and 1,158,244 (table near p. 586 of the text), i.e. more than one million.
  - Full Split-P equation (Eq. 10): 1.1(sin2x sinz cosy + sin2y sinx cosz + sin2z siny cosx) − 0.2(cos2x cos2y + cos2y cos2z + cos2z cos2x) − 0.4(cos2x + cos2y + cos2z). This matches the project code; DACN Table 2-1 is missing the last two terms.
- **DACN v3 claims:**
  - ✅ Line 429.
  - ✅ Line 528 ("sheet beats skeletal").

## zhang2027: Zhang et al., Thin-Walled Struct. 232:115712 (2027) (file 08)
- **Does:**
  - Sensitivity-based FE model updating of additively manufactured lattice-core sandwich panels.
  - The panel is modelled as homogeneous, with stiffness from NIAH (numerical asymptotic homogenisation).
  - Modal eigenvalue sensitivities; validated on a numerical example and a modal test with a **BCC** core.
- **Does NOT:**
  - Study TPMS cores itself (it only cites others who did).
  - Analyse static strength or fatigue.
- **Citable:**
  - Updating reduces the natural-frequency errors with a fast convergence rate. The abstract is qualitative.
- **DACN v3 claims:**
  - ✅ Line 431 ("equivalent properties must be identified, not assumed").
  - ⚠️ Line 1600 cites it for "modal analysis" as future work; that use is fine.

## hunady2026: Huňady et al., J. Compos. Sci. 10(11):623 (2026) (file 10)
- **Does:**
  - Modal identification of equivalent E, ν and G of 3D-printed lattice-core plates (infill 20–100 %).
  - Homogenised orthotropic plate with square symmetry; Ritz method; objective combining frequency error and MAC.
  - The independent G (twisting stiffness D66) reveals a non-monotonic deviation from isotropy with infill density.
- **Does NOT:**
  - Define any "η_D66" factor, or a "modal equivalent shear stiffness efficiency factor". These terms do not appear.
  - Use the Zener anisotropy ratio.
  - Use metal or TPMS sheets.
- **Citable:**
  - D66 is the twisting stiffness and is not constrained by the other coefficients in the square-symmetric model.
  - Isotropic models predict worse at intermediate infill densities.
  - Nominal material properties are limited for FE.
- **DACN v3 claims:**
  - ❌ Nomenclature line 356: "η_D66 … factor \cite{hunady2026}". Remove η_D66, or define it as your own quantity without this citation.
  - ❌ Line 569 and line 1551: citing Huňady for the Zener A ratio. Cite only `zener1948` (no local PDF) or the RVE literature.
  - ✅ Line 431.

## gu2026: Gu et al., Comput. Methods Appl. Mech. Eng. 457:118971 (2026) (file 09)
- **Does:**
  - Multiscale isogeometric topology optimisation with microscale high-cycle fatigue damage constraints, for lattices with AM-induced geometric defects.
  - 2D and 3D numerical examples only.
- **Does NOT:**
  - Include experiments.
  - Use Ti-6Al-4V bracket data.
- **DACN v3 claims:**
  - ✅ Line 432.
  - ✅ Line 1600 (future work).

## schoen1970: Schoen, NASA TN D-5541 (1970) (file 14)
- **Does:**
  - Geometric catalogue of infinite periodic minimal surfaces without self-intersections: the Schwarz surfaces D, P, H and CLP, and new surfaces including the gyroid (G) and I-WP.
- **Does NOT:**
  - Give the **trigonometric nodal approximations** f(X,Y,Z) used in DfAM. None were found in the text; the only trig expression is a local derivation.
  - Say anything about mechanical performance of sheet vs strut lattices.
- **DACN v3 claims:**
  - ✅ Line 523 ("cataloged by Schoen").
  - ⚠️ Line 427: the claim "sheet TPMS outperform …" must rest on `alketan2019` alone (which has no local PDF, so it is UNVERIFIED).
  - ❌ Line 532 (Table 2-1 caption) cites `schoen1970` for the level-set equations. Cite `gairola2025` (verified Eq. 8–10) or `alketan2019` (unverified) instead.

## Nemade & Shikalgar, IOSR-JMCE 17(2):44–48 (2020) (file 18)
- **Does:**
  - Compares meshing strategies on a plate with four bolt holes in **ANSYS**.
  - Mesh quality judged by element count, ANSYS element quality (0–1), aspect ratio and Jacobian ratio.
- **Does NOT:**
  - Give Abaqus criteria.
  - Give thresholds that transfer directly to C3D10 or C3D8 in Abaqus.
- **Status in v3:** no longer cited.
- **Rule:** if it is used again, cite it only as "ANSYS mesh-quality metrics". Never quote its thresholds as Abaqus acceptance limits.

---

## Fix list status (resolved in DACN v3.2 / v3.3, 2026-12-09)
All 8 items from Batches 1–2 (plus clarifying Ch4 Fig. 10 as Maraging steel and removing `\eta_{D66}` in VI Ch3) have been applied in `v3.2`–`v3.3`. Verified in Table 2-1 that all three Split-P terms (`- 0.2(...) - 0.4(...)`) were already present on two lines (`EN L530–531`, `VI L557–558`). Remaining open only: `alketan2019` and book/manual sources still have `UNVERIFIED_NO_LOCAL_PDF`.

### Historical fix list (from batch 1)
1. Table 2-1: complete the Split-P equation; cite `gairola2025` (not `schoen1970`) for the level-set formulas.
2. Remove `η_D66` from the nomenclature, or drop the `hunady2026` citation from it. Also remove `hunady2026` from the Zener-A citations (lines 569, 1551).
3. Line 409: replace "SIMP" with "density-based topology optimisation (Ansys 2019 R1)".
4. Line 428: say "D-type secondary infill in a P/I-WP framework (28 %)", and note that Gyroid leads at 33 %.
5. Line 424: add "AlSi10Mg strut cells" for `jia2024`.
6. Line 427: base the sheet-vs-strut claim on `alketan2019` only, and get its PDF to verify it.

---

## Batch 2

## hu2022: Hu et al., Comput. Struct. 271:106861 (2022) (file 05)
- **Does:**
  - Concurrent multiscale TO: a velocity-field level set at the macroscale keeps a **uniform outer coating**; layer-wise graded lattice microstructures at the microscale come from a density method.
  - Effective properties by asymptotic homogenisation.
  - Objective: maximise the fundamental eigenfrequency.
  - Numerical examples, plus 3D-printed prototypes shown for manufacturability.
- **Does NOT:**
  - Analyse static strength or stress.
  - Model an explicit lattice in the FE.
  - Use Ti-6Al-4V or TPMS.
- **Citable:**
  - Graded infill beats periodic uniform infill. Example: two-layer 5.98 Hz vs uniform 5.51 Hz, more than 8 % higher.
  - Coating thickness has a limited influence on the microstructures.
- **DACN v3 claims:** ✅ Line 425. ✅ Line 446 ("skin + core concept; homogenised core").

## wang2021: Wang et al., Chin. J. Aeronaut. 34(5) (2021) (file 07)
- **Does:**
  - Two-step method: classical TO finds the solid load paths; the remaining domain is rebuilt as a **strut (beam-element) lattice** from the FE mesh.
  - Lattice-based optimisation of strut cross-sections.
  - Examples: a satellite payload adapter (F1 16 kN, F2 4 kN) and a hypersonic-vehicle rudder.
- **Does NOT:**
  - Use TPMS sheets.
  - Use a continuous solid **outer skin** around the lattice. The solid parts are TO branches; the adapter has a conical shell region.
  - Print or test parts (numerical examples only).
- **Citable:**
  - Payload adapter: maximum von Mises **66.71 MPa at the interface between solid elements and beam elements**.
  - Rudder: maximum stress 215.1 / 212.7 MPa at the connecting shaft, caused by a sharp corner.
- **DACN v3 claims:**
  - ✅ Line 423: "stress peak appears at a solid–strut junction".
  - ⚠️ "a solid shell carries the main load, graded cells fill low-stress regions": say "TO solid branches carry the main load; struts with optimised cross-sections fill the rest".

## noor2026: Noor, Polymers 18(19):2321 (2026) (file 11)
- **Does:**
  - Stress-guided infill for FDM PLA L-brackets.
  - FEA defines low-, intermediate- and high-stress zones; uniform, two-region and three-region layouts compared.
  - Mesh 0.8 mm (change < 0.8 % between meshes).
  - Reported quantities: failure load, mass, specific failure load, print time and energy.
- **Does NOT:**
  - Use metal or lattices (FDM infill patterns only).
  - Use a safety factor.
- **Citable:**
  - **80 specimens** in total, with n = 8 replicates per configuration.
  - Moderate two-region layouts give the highest specific failure load.
  - More segmentation or steeper gradients do not give proportional strength gains.
- **DACN v3 claims:**
  - ✅ Line 430. ✅ Nomenclature line 368 (SFL = F_max/m).
  - ⚠️ Line 449 uses Noor for "SF/m": Noor uses F_max/m, so present SF/m as your own analogue.

## Fix list additions (batch 2)
7. Line 423: correct the description of the `wang2021` structure (TO solid branches + strut lattice, not a shell).
8. Line 449: say that SF/m is this project's analogue of Noor's F_max/m.
