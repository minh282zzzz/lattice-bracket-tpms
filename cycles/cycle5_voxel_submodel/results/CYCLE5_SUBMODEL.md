# Cycle 5 explicit voxel submodel report

ODB: `D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle5_voxel_submodel\results\cycle5_sub.odb`; stats: `D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle5_voxel_submodel\results\cycle5_sub_stats.json`.
Last frame of last step: SUB; frame value: 1.0.
All voxels: Ti-6Al-4V; yield = 882.528 MPa. SF = yield / Mises.
Threshold for element count: Mises > 588.352000 MPa (SF < 1.5) at any IP.
Percentiles: nearest rank ceil(p*N), pooled unweighted integration points.
Centroids: average of eight undeformed corner coordinates, mm.
Interior: centroid distance > 2*h from every actual mesh box face;
LATTICE_V additionally excludes any element sharing a node with SKIN_V.
h = 0.15 mm; actual faces x/y/z = [(103.0, 119.05), (-5.0, 5.049999999999999), (44.0, 66.05)]; skin-touching lattice elements = 22406.
Actual upper face = lower + round((requested upper-lower)/h)*h, matching the generator.
Raw results include all artefacts; interior results are diagnostics, not whole-part certification.

| Set | Scope | Elements | IPs | Max MPa | SF max | P99.9 MPa | SF P99.9 | P99 MPa | SF P99 | Elements above threshold | Max element / IP | Max centroid mm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| SKIN_V | raw | 501084 | 4008672 | 759.915161 | 1.161351 | 463.379120 | 1.904548 | 382.772308 | 2.305621 | 80 | 193248 / 4 | 106.825001, -1.775000, 49.625000 |
| SKIN_V | interior | 453493 | 3627944 | 759.915161 | 1.161351 | 461.288727 | 1.913179 | 380.767120 | 2.317763 | 77 | 193248 / 4 | 106.825001, -1.775000, 49.625000 |
| LATTICE_V | raw | 131969 | 1055752 | 831.581360 | 1.061265 | 364.539612 | 2.420939 | 259.340302 | 3.402973 | 15 | 198156 / 5 | 106.975002, -1.775000, 49.475000 |
| LATTICE_V | interior | 102332 | 818656 | 765.055786 | 1.153547 | 347.137238 | 2.542303 | 244.611557 | 3.607875 | 6 | 222030 / 4 | 107.875000, -3.125000, 50.975000 |

Max ties select the lowest element label, then lowest IP.

Cycle-4 homogenised core: min SF = 1.401, Diamond 0.60, first-yield = 208.6 MPa,
at approximately (115.0, 0.2, 57.0) mm. Homogenised Mises = 208.6/1.401 = 148.893647 MPa.
Using the first-yield calibration, equivalent wall Mises = (208.6/1.401)*(882.528/208.6) = 629.927195 MPa;
equivalent wall-level SF = 882.528/(882.528/1.401) = 1.401.
Dividing Ti64 yield directly by homogenised stress would give 5.927237 and omits wall stress amplification.
This calibration is a scalar first-yield estimate, not a reconstruction of the local multiaxial wall stress.
Comparison, explicit lattice raw: max-based wall SF = 1.061265, more critical than cycle-4 equivalent wall SF 1.401.
Comparison, explicit lattice interior: max-based wall SF = 1.153547, more critical than cycle-4 equivalent wall SF 1.401.
