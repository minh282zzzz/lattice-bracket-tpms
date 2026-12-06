# Verification P0-P4 of the graded design

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
P1: skin_v2_compact 365,756 C3D10, 0 non-positive Jacobians over 6.58M checks. P2: distributed bearing load (*Dsload TRVEC).

## Lattice
Graded Diamond as above; P4 isolates grading vs uniform density.

## Results
- P2: mass 0.2721 kg, stiffness 7,014 N/mm, lattice max 564.3 MPa (SF raw 1.56), skin SF raw 1.74.

## Pictures

![Lattice element stress (no nodal averaging)](img/p0_lattice_quilt_iso.png)
*Lattice element stress (no nodal averaging)*

![Repaired skin mesh](img/p1_skin_v2_pocket_zoom.png)
*Repaired skin mesh*

![Tie gaps, section](img/p2_tie_gaps_section.png)
*Tie gaps, section*
