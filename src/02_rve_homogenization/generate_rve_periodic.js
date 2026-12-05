// Multi-TPMS sheet-lattice RVE voxel mesher with 3D Periodic Boundary Conditions (PBC).
// Usage: node generate_rve_periodic.js <type=gyroid|diamond|schwarzp|iwp|splitp> <L=4> <rho=0.40> <ncell=2> <vpc=24> <out> <load=z|shear13>
//
// Macroscopic kinematics via dummy reference nodes RPX, RPY, RPZ (carrying displacement gradient columns H[:,0], H[:,1], H[:,2]):
//   u(x + side*e_x) - u(x) - side * u_RPX = 0   (and similarly RPY for y, RPZ for z)
// Load cases (EPS = 0.005):
//   - z       : RPZ dof3 = 0.005 (eps_zz = 0.005); RPX dof1, RPY dof2 free (uniaxial stress); all other RP dofs = 0.
//   - shear13 : RPZ dof1 = 0.0025, RPX dof3 = 0.0025 (pure engineering shear gamma_xz = 0.005, symmetric H); other RP dofs = 0.
//
// Macroscopic stress & modulus formulas from *Node Print RF at RP nodes:
//   Spec formulas (if RF_RP is force-scaled):
//     G13 = (RF of RPZ dof1 / side^2) / 0.005
//     E_z = (RF of RPZ dof3 / side^2) / 0.005
//   IMPORTANT virtual-work scaling note: because *Equation uses coefficient -(side) on u_RP (so u_RP stores dimensionless H_ij
//   rather than displacement side*H_ij), the solver's work-conjugate reaction at RP is RF_RP = dU/dH = sigma * side^3 (= F_face * side).
//   Therefore, divide raw solver RF_RP by side^3 (= RVE volume) when u_RP = 0.005 (or 0.0025+0.0025):
//     G13_exact = (RF_RPZ_dof1 / side^3) / 0.005,   E_z_exact = (RF_RPZ_dof3 / side^3) / 0.005

const fs = require('fs');
const assert = require('assert');

const TYPE = (process.argv[2] || 'gyroid').toLowerCase();
const [L = 4, RHO = 0.40, NC = 2, VPC = 24] = process.argv.slice(3, 7).map(Number);
const OUT = process.argv[7] || `rve_${TYPE}_pbc`;
const LOAD = (process.argv[8] || 'z').toLowerCase();

if (LOAD !== 'z' && LOAD !== 'shear13') {
  throw new Error('Unknown load mode: ' + LOAD + ' (expected z or shear13)');
}
if (!(L > 0) || !(RHO > 0 && RHO < 1) || !Number.isInteger(NC) || NC < 1 || !Number.isInteger(VPC) || VPC < 2) {
  throw new Error(`Invalid parameters: L=${L}, rho=${RHO}, ncell=${NC}, vpc=${VPC}`);
}

const N = NC * VPC;
const h = L / VPC;
const side = NC * L;
const k = (2 * Math.PI) / L;

function tpms(x, y, z) {
  const sx = Math.sin(x), cx = Math.cos(x);
  const sy = Math.sin(y), cy = Math.cos(y);
  const sz = Math.sin(z), cz = Math.cos(z);
  if (TYPE === 'gyroid') return sx * cy + sy * cz + sz * cx;
  if (TYPE === 'diamond') return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz;
  if (TYPE === 'schwarzp') return cx + cy + cz;
  if (TYPE === 'iwp') return 2 * (cx * cy + cy * cz + cz * cx) - (Math.cos(2 * x) + Math.cos(2 * y) + Math.cos(2 * z));
  if (TYPE === 'splitp') {
    const s2x = Math.sin(2 * x), c2x = Math.cos(2 * x);
    const s2y = Math.sin(2 * y), c2y = Math.cos(2 * y);
    const s2z = Math.sin(2 * z), c2z = Math.cos(2 * z);
    return 1.1 * (s2x * sz * cy + s2y * sx * cz + s2z * sy * cx)
      - 0.2 * (c2x * c2y + c2y * c2z + c2z * c2x)
      - 0.4 * (c2x + c2y + c2z);
  }
  throw new Error('Unknown TPMS type: ' + TYPE);
}

// 1. Evaluate level-set on periodic unit-cell grid (exact period VPC voxels = L in x, y, z)
const F = new Float32Array(N * N * N);
const id = (i, j, l) => i + N * (j + N * l);
let fmax = 0;
for (let l = 0; l < N; l++) {
  const zl = ((l % VPC) + 0.5) * h * k;
  for (let j = 0; j < N; j++) {
    const yj = ((j % VPC) + 0.5) * h * k;
    for (let i = 0; i < N; i++) {
      const xi = ((i % VPC) + 0.5) * h * k;
      const v = Math.abs(tpms(xi, yj, zl));
      F[id(i, j, l)] = v;
      if (v > fmax) fmax = v;
    }
  }
}

// Bisection for threshold T matching target relative density RHO
const frac = t => {
  let c = 0;
  for (let n = 0; n < F.length; n++) if (F[n] < t) c++;
  return c / F.length;
};
let lo = 0, hi = fmax + 0.1;
for (let it = 0; it < 40; it++) {
  const m = (lo + hi) / 2;
  if (frac(m) < RHO) lo = m; else hi = m;
}
const T = (lo + hi) / 2;
const S = new Uint8Array(F.length);
for (let n = 0; n < F.length; n++) S[n] = F[n] < T ? 1 : 0;

// Keep largest PERIODIC 6-connected solid component (wraps across opposite faces of [0, side]^3)
const lab = new Int32Array(F.length).fill(-1);
const sizes = [];
const DIRS6 = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
for (let s = 0; s < F.length; s++) {
  if (!S[s] || lab[s] >= 0) continue;
  const c = sizes.length;
  let cnt = 0;
  const st = [s];
  lab[s] = c;
  while (st.length) {
    const p = st.pop();
    cnt++;
    const i = p % N, j = ((p / N) | 0) % N, l = (p / (N * N)) | 0;
    for (const [di, dj, dl] of DIRS6) {
      const a = (i + di + N) % N;
      const b = (j + dj + N) % N;
      const e = (l + dl + N) % N;
      const q = id(a, b, e);
      if (S[q] && lab[q] < 0) {
        lab[q] = c;
        st.push(q);
      }
    }
  }
  sizes.push(cnt);
}
assert(sizes.length > 0, 'No solid voxels generated');
let big = 0;
for (let c = 1; c < sizes.length; c++) if (sizes[c] > sizes[big]) big = c;
let removed = 0;
for (let s = 0; s < F.length; s++) {
  if (S[s] && lab[s] !== big) {
    S[s] = 0;
    removed++;
  }
}

// Verify exact L-periodicity of solid voxel array S
for (let l = 0; l < N; l++) {
  for (let j = 0; j < N; j++) {
    for (let i = 0; i < N; i++) {
      const v = S[id(i, j, l)];
      assert.strictEqual(v, S[id((i + VPC) % N, j, l)], 'S not L-periodic in x');
      assert.strictEqual(v, S[id(i, (j + VPC) % N, l)], 'S not L-periodic in y');
      assert.strictEqual(v, S[id(i, j, (l + VPC) % N)], 'S not L-periodic in z');
    }
  }
}

// 2. Build C3D8 elements and ONLY nodes belonging to solid elements
const M = N + 1;
const nodeId = new Int32Array(M * M * M).fill(0);
const nid = (i, j, l) => i + M * (j + M * l);
const nodes = [];
const nodeGrid = []; // 0-indexed [ix, iy, iz] for each solid node
const elems = [];

const coordVal = idx => (idx === 0 ? 0 : idx === N ? side : idx * h);
const getN = (i, j, l) => {
  const q = nid(i, j, l);
  if (!nodeId[q]) {
    nodes.push([coordVal(i), coordVal(j), coordVal(l)]);
    nodeGrid.push([i, j, l]);
    nodeId[q] = nodes.length;
  }
  return nodeId[q];
};

for (let l = 0; l < N; l++) {
  for (let j = 0; j < N; j++) {
    for (let i = 0; i < N; i++) {
      if (S[id(i, j, l)]) {
        elems.push([
          getN(i, j, l), getN(i + 1, j, l), getN(i + 1, j + 1, l), getN(i, j + 1, l),
          getN(i, j, l + 1), getN(i + 1, j, l + 1), getN(i + 1, j + 1, l + 1), getN(i, j + 1, l + 1)
        ]);
      }
    }
  }
}

const numSolidNodes = nodes.length;
const rhoAch = elems.length / F.length;

// Identify face node sets by coordinates (only solid-element nodes exist so far)
const tol = h * 1e-5;
const faces = {};
for (const [name, ax, val] of [['X0', 0, 0], ['X1', 0, side], ['Y0', 1, 0], ['Y1', 1, side], ['Z0', 2, 0], ['Z1', 2, side]]) {
  faces[name] = [];
  for (let n = 0; n < numSolidNodes; n++) {
    if (Math.abs(nodes[n][ax] - val) < tol) faces[name].push(n + 1);
  }
}

// Verify opposite faces have identical node counts (holds for all 5 periodic TPMS)
assert.strictEqual(faces.X0.length, faces.X1.length, `X0/X1 count mismatch: ${faces.X0.length} vs ${faces.X1.length}`);
assert.strictEqual(faces.Y0.length, faces.Y1.length, `Y0/Y1 count mismatch: ${faces.Y0.length} vs ${faces.Y1.length}`);
assert.strictEqual(faces.Z0.length, faces.Z1.length, `Z0/Z1 count mismatch: ${faces.Z0.length} vs ${faces.Z1.length}`);

// Coordinate-based lookup key for boundary node pairing
const coordKey = (x, y, z) => `${Math.round(x / h)},${Math.round(y / h)},${Math.round(z / h)}`;
const coordToNode = new Map();
for (let n = 0; n < numSolidNodes; n++) {
  const [x, y, z] = nodes[n];
  const key = coordKey(x, y, z);
  assert(!coordToNode.has(key), `Duplicate node coordinate at ${key}`);
  coordToNode.set(key, n + 1);
}

// Group boundary nodes into periodic torus equivalence classes ((x mod side), (y mod side), (z mod side)).
// - Face interiors: pairs (0, y, z) [master] <-> (side, y, z) [slave] (likewise Y and Z).
// - Edge interiors: up to 4 edge nodes paired against 1 master edge node.
// - Corners: up to 8 corner nodes paired against 1 master corner node.
const torusGroups = new Map();
let totalBoundaryNodes = 0;
for (let n = 0; n < numSolidNodes; n++) {
  const [x, y, z] = nodes[n];
  const onX = Math.abs(x) < tol || Math.abs(x - side) < tol;
  const onY = Math.abs(y) < tol || Math.abs(y - side) < tol;
  const onZ = Math.abs(z) < tol || Math.abs(z - side) < tol;
  if (!onX && !onY && !onZ) continue;
  totalBoundaryNodes++;
  const ix = Math.round(x / h), iy = Math.round(y / h), iz = Math.round(z / h);
  const tKey = `${ix % N},${iy % N},${iz % N}`;
  if (!torusGroups.has(tKey)) torusGroups.set(tKey, []);
  torusGroups.get(tKey).push({ nodeNum: n + 1, x, y, z, ix, iy, iz });
}

const pairs = []; // { slave, master, sx, sy, sz, kind }
const dependentNodes = new Set();
const masterNodes = new Set();
let cornerMasterNode = 0;
let pairedBoundaryNodes = 0;
let singleSideStaircaseNodes = 0;
let facePairsX = 0, facePairsY = 0, facePairsZ = 0, edgePairs = 0, cornerPairs = 0;

for (const [tKey, members] of torusGroups.entries()) {
  // Sort so '-' faces/edges/corner (0 coordinates) come first -> master is always on '-' side
  members.sort((a, b) => {
    const sa = (a.ix === N ? 1 : 0) + (a.iy === N ? 1 : 0) + (a.iz === N ? 1 : 0);
    const sb = (b.ix === N ? 1 : 0) + (b.iy === N ? 1 : 0) + (b.iz === N ? 1 : 0);
    if (sa !== sb) return sa - sb;
    if (a.iz !== b.iz) return a.iz - b.iz;
    if (a.iy !== b.iy) return a.iy - b.iy;
    return a.ix - b.ix;
  });

  if (members.length === 1) {
    // Check that this boundary node truly faces ONLY void pore space across the periodic boundary
    // (on tilted non-mirror TPMS like gyroid/diamond/splitp, voxel i=0 at +h/2 vs i=N-1 at side-h/2
    // creates 1-voxel staircase steps whose opposite periodic octants are all void; on mirror TPMS
    // like schwarzp/iwp, singleSideStaircaseNodes === 0).
    const m0 = members[0];
    const [kx, ky, kz] = [m0.ix % N, m0.iy % N, m0.iz % N];
    for (let dz = -1; dz <= 0; dz++) {
      for (let dy = -1; dy <= 0; dy++) {
        for (let dx = -1; dx <= 0; dx++) {
          const vx = (kx + dx + N) % N;
          const vy = (ky + dy + N) % N;
          const vz = (kz + dz + N) % N;
          if (!S[id(vx, vy, vz)]) continue;
          // Corner of solid voxel (vx, vy, vz) corresponding to torus vertex (kx, ky, kz)
          const cix = vx + (dx === -1 ? 1 : 0);
          const ciy = vy + (dy === -1 ? 1 : 0);
          const ciz = vz + (dz === -1 ? 1 : 0);
          assert(
            cix === m0.ix && ciy === m0.iy && ciz === m0.iz,
            `Unpaired periodic solid-interface node at torus (${tKey}): (${m0.ix},${m0.iy},${m0.iz}) missing (${cix},${ciy},${ciz})`
          );
        }
      }
    }
    singleSideStaircaseNodes++;
    continue;
  }

  pairedBoundaryNodes += members.length;
  const master = members[0];
  masterNodes.add(master.nodeNum);
  const boundaryDims = (master.ix % N === 0 ? 1 : 0) + (master.iy % N === 0 ? 1 : 0) + (master.iz % N === 0 ? 1 : 0);
  if (boundaryDims === 3 && !cornerMasterNode) {
    cornerMasterNode = master.nodeNum;
  }

  for (let m = 1; m < members.length; m++) {
    const slave = members[m];
    assert(!dependentNodes.has(slave.nodeNum), `Node ${slave.nodeNum} constrained as dependent twice`);
    dependentNodes.add(slave.nodeNum);

    const sx = Math.round((slave.x - master.x) / side);
    const sy = Math.round((slave.y - master.y) / side);
    const sz = Math.round((slave.z - master.z) / side);
    assert(sx !== 0 || sy !== 0 || sz !== 0, `Zero periodic shift between ${slave.nodeNum} and ${master.nodeNum}`);
    assert(Math.abs(sx) <= 1 && Math.abs(sy) <= 1 && Math.abs(sz) <= 1, 'Invalid shift magnitude');

    if (boundaryDims === 1) {
      if (sx !== 0) facePairsX++;
      else if (sy !== 0) facePairsY++;
      else facePairsZ++;
    } else if (boundaryDims === 2) {
      edgePairs++;
    } else {
      cornerPairs++;
    }
    pairs.push({ slave: slave.nodeNum, master: master.nodeNum, sx, sy, sz });
  }
}

// 3. Add 3 dummy reference nodes RPX, RPY, RPZ far outside [0, side]^3
const idRPX = nodes.length + 1;
nodes.push([-10 * side, -10 * side, -10 * side]);
const idRPY = nodes.length + 1;
nodes.push([-11 * side, -10 * side, -10 * side]);
const idRPZ = nodes.length + 1;
nodes.push([-12 * side, -10 * side, -10 * side]);

// Choose 1 master corner (or interior node if corners are void, e.g. schwarzp/iwp) to fix rigid body translation
let pinNode = cornerMasterNode;
if (!pinNode) {
  let bestDist2 = Infinity;
  const cx = 0.5 * side, cy = 0.5 * side, cz = 0.5 * side;
  for (let n = 0; n < numSolidNodes; n++) {
    const nodeNum = n + 1;
    if (dependentNodes.has(nodeNum)) continue;
    const [x, y, z] = nodes[n];
    const d2 = (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2;
    if (d2 < bestDist2) {
      bestDist2 = d2;
      pinNode = nodeNum;
    }
  }
}
assert(pinNode > 0 && !dependentNodes.has(pinNode), 'Invalid rigid-body pin node');

// Build *Equation constraints: 3 equations per node pair (dof = 1..3)
//   u_slave - u_master - (sx*side)*u_RPX - (sy*side)*u_RPY - (sz*side)*u_RPZ = 0
const equations = [];
const depDofCheck = new Set();
for (const { slave, master, sx, sy, sz } of pairs) {
  assert(!dependentNodes.has(master), `Master node ${master} is also a dependent node`);
  for (let dof = 1; dof <= 3; dof++) {
    const depKey = `${slave}:${dof}`;
    assert(!depDofCheck.has(depKey), `Duplicate dependent DOF ${depKey}`);
    depDofCheck.add(depKey);

    const terms = [
      [slave, dof, 1],
      [master, dof, -1]
    ];
    if (sx !== 0) terms.push([idRPX, dof, -sx * side]);
    if (sy !== 0) terms.push([idRPY, dof, -sy * side]);
    if (sz !== 0) terms.push([idRPZ, dof, -sz * side]);
    equations.push(terms);
  }
}

// 7. Self-check assertions
assert(
  Math.abs(rhoAch - RHO) <= 0.02 && Math.abs(rhoAch - RHO) / RHO <= 0.02,
  `Achieved density ${rhoAch.toFixed(5)} deviates > 2% from target ${RHO}`
);
assert(facePairsX > 0 && facePairsY > 0 && facePairsZ > 0, 'Missing periodic pairs on one or more face directions');
assert.strictEqual(dependentNodes.size, pairs.length, 'Dependent node count mismatch (duplicate slave node)');
assert.strictEqual(equations.length, 3 * pairs.length, 'Equation count must equal 3 * pairs');
if (TYPE === 'schwarzp' || TYPE === 'iwp') {
  assert.strictEqual(singleSideStaircaseNodes, 0, `${TYPE} is mirror-symmetric so 100% of boundary nodes must pair`);
}

// Format .inp file (Abaqus / CalculiX compatible)
const fmtCoeff = v => {
  if (Number.isInteger(v)) return `${v}.`;
  const s = String(+v.toPrecision(12));
  return s.includes('.') || s.includes('e') || s.includes('E') ? s : `${s}.`;
};
const w = [];
w.push(
  '** Macroscopic PBC stress & modulus formulas from *Node Print RF at RP nodes:',
  '**   Spec notation : G13 = (RF of RPZ dof1 / side^2) / 0.005,  E_z = (RF of RPZ dof3 / side^2) / 0.005',
  '**   Work-conjugate: since *Equation uses -(side)*u_RP (u_RP = strain H_ij), RF_RP = sigma * side^3 (= F_face * side),',
  `**                   so with raw solver RF_RP divide by side^3 = ${(side ** 3).toFixed(6)}: G13 = (RF_RPZ_1 / side^3) / 0.005, E_z = (RF_RPZ_3 / side^3) / 0.005`,
  '*Heading',
  `sheet ${TYPE} PBC RVE L=${L} rho=${RHO} ncell=${NC} vpc=${VPC} side=${side} load=${LOAD} (mm)`,
  '*Node'
);
for (let n = 0; n < nodes.length; n++) {
  const p = nodes[n];
  w.push(`${n + 1}, ${p[0].toFixed(6)}, ${p[1].toFixed(6)}, ${p[2].toFixed(6)}`);
}

w.push('*Element, type=C3D8, elset=LATTICE');
for (let e = 0; e < elems.length; e++) {
  w.push(`${e + 1}, ${elems[e].join(', ')}`);
}

for (const [fName, ids] of Object.entries(faces)) {
  w.push(`*Nset, nset=${fName}`);
  for (let a = 0; a < ids.length; a += 16) w.push(ids.slice(a, a + 16).join(', '));
}
w.push('*Nset, nset=RPX', `${idRPX}`);
w.push('*Nset, nset=RPY', `${idRPY}`);
w.push('*Nset, nset=RPZ', `${idRPZ}`);
w.push('*Nset, nset=RP', `${idRPX}, ${idRPY}, ${idRPZ}`);
w.push('*Nset, nset=PIN', `${pinNode}`);

// Write *Equation block (at most 4 terms = 12 entries per data line for Abaqus & CalculiX compatibility)
w.push('*Equation');
for (const terms of equations) {
  w.push(`${terms.length}`);
  for (let a = 0; a < terms.length; a += 4) {
    const chunk = terms.slice(a, a + 4);
    w.push(chunk.map(([nd, df, cf]) => `${nd}, ${df}, ${fmtCoeff(cf)}`).join(', '));
  }
}

// Material & section (same Ti-6Al-4V as mesher3.js)
w.push(
  '*Material, name=TI64',
  '*Elastic',
  '113763., 0.35',
  '*Density',
  '4.43e-09',
  '*Solid Section, elset=LATTICE, material=TI64',
  ','
);

// 4 & 5. Step, load cases, and outputs
const EPS = 0.005;
if (LOAD === 'z') {
  w.push(
    '*Step, name=PBC_Z, nlgeom=NO',
    '*Static',
    '1., 1., 1e-05, 1.',
    '*Boundary',
    'PIN, 1, 3, 0.',
    'RPX, 2, 3, 0.',
    'RPY, 1, 1, 0.',
    'RPY, 3, 3, 0.',
    'RPZ, 1, 2, 0.',
    `RPZ, 3, 3, ${EPS.toExponential(6)}`
  );
} else {
  const HALF_GAMMA = 0.5 * EPS; // 0.0025: gamma_xz = H_xz + H_zx = 0.0025 + 0.0025 = 0.005
  w.push(
    '*Step, name=PBC_SHEAR13, nlgeom=NO',
    '*Static',
    '1., 1., 1e-05, 1.',
    '*Boundary',
    'PIN, 1, 3, 0.',
    'RPX, 1, 2, 0.',
    `RPX, 3, 3, ${HALF_GAMMA.toExponential(6)}`,
    'RPY, 1, 3, 0.',
    `RPZ, 1, 1, ${HALF_GAMMA.toExponential(6)}`,
    'RPZ, 2, 3, 0.'
  );
}

w.push(
  '*Output, field',
  '*Node Output',
  'U, RF',
  '*Element Output',
  'S, E',
  '*Node Print, nset=RP, totals=NO',
  'RF',
  '*End Step'
);

fs.writeFileSync(OUT + '.inp', w.join('\n') + '\n');

const stats = {
  type: TYPE,
  load: LOAD,
  L,
  side,
  rho_target: RHO,
  rho_achieved: +rhoAch.toFixed(4),
  threshold_t: +T.toFixed(5),
  ncell: NC,
  vpc: VPC,
  nodes_solid: numSolidNodes,
  nodes: nodes.length,
  elements: elems.length,
  islands_removed: removed,
  rp_nodes: { RPX: idRPX, RPY: idRPY, RPZ: idRPZ, pin: pinNode },
  face_nodes: {
    X0: faces.X0.length, X1: faces.X1.length,
    Y0: faces.Y0.length, Y1: faces.Y1.length,
    Z0: faces.Z0.length, Z1: faces.Z1.length
  },
  boundary_nodes_total: totalBoundaryNodes,
  boundary_nodes_paired: pairedBoundaryNodes,
  boundary_nodes_void_facing_staircase: singleSideStaircaseNodes,
  pair_breakdown: {
    face_x: facePairsX,
    face_y: facePairsY,
    face_z: facePairsZ,
    edges: edgePairs,
    corners: cornerPairs
  },
  node_pairs: pairs.length,
  equations: equations.length,
  G_formula: 'G13 = (RF of RPZ dof1 / side^2) / 0.005  [Note: with -side*u_RP in *Equation, solver RF_RP = tau13*side^3, so use (RF_RPZ_dof1 / side^3) / 0.005]',
  E_formula: 'E_z = (RF of RPZ dof3 / side^2) / 0.005  [Note: with -side*u_RP in *Equation, solver RF_RP = sigma_zz*side^3, so use (RF_RPZ_dof3 / side^3) / 0.005]'
};

fs.writeFileSync(OUT + '_stats.json', JSON.stringify(stats, null, 2) + '\n');
console.log(JSON.stringify(stats));
