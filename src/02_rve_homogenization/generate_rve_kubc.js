// Multi-TPMS sheet-lattice RVE voxel mesher (Gyroid, Diamond, Schwarz-P, I-WP, Split-P).
// Usage: node generate_rve_kubc.js <type=gyroid|diamond|schwarzp|iwp|splitp> <L=4> <rho=0.40> <ncell=2> <vpc=24> <out> [load=z|shear]
// KUBC gives an upper bound of G*; the old free-lateral-face shear in mesher2 was too soft (gyroid 2634 vs ~5550 MPa).
const fs = require('fs');
const TYPE = (process.argv[2] || 'gyroid').toLowerCase();
const [L = 4, RHO = 0.40, NC = 2, VPC = 24] = process.argv.slice(3, 7).map(Number);
const OUT = process.argv[7] || `rve_${TYPE}`;
const LOAD = (process.argv[8] || 'z').toLowerCase();
if (LOAD !== 'z' && LOAD !== 'shear') {
  throw new Error('Unknown load mode: ' + LOAD + ' (expected z or shear)');
}
const N = NC * VPC, h = L / VPC, k = 2 * Math.PI / L;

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

const F = new Float32Array(N * N * N);
const id = (i, j, l) => i + N * (j + N * l);
let fmax = 0;
for (let l = 0; l < N; l++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const v = Math.abs(tpms((i + 0.5) * h * k, (j + 0.5) * h * k, (l + 0.5) * h * k));
  F[id(i, j, l)] = v;
  if (v > fmax) fmax = v;
}

const frac = t => { let c = 0; for (let i = 0; i < F.length; i++) if (F[i] < t) c++; return c / F.length; };
let lo = 0, hi = fmax + 0.1;
for (let it = 0; it < 40; it++) { const m = (lo + hi) / 2; frac(m) < RHO ? lo = m : hi = m; }
const T = (lo + hi) / 2;
const S = new Uint8Array(F.length);
for (let n = 0; n < F.length; n++) S[n] = F[n] < T ? 1 : 0;

// Keep largest face-connected component
const lab = new Int32Array(F.length).fill(-1), sizes = [];
for (let s = 0; s < F.length; s++) {
  if (!S[s] || lab[s] >= 0) continue;
  const c = sizes.length; let cnt = 0; const st = [s]; lab[s] = c;
  while (st.length) {
    const p = st.pop(); cnt++;
    const i = p % N, j = ((p / N) | 0) % N, l = (p / (N * N)) | 0;
    for (const [di, dj, dl] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]) {
      const a = i + di, b = j + dj, e = l + dl;
      if (a < 0 || b < 0 || e < 0 || a >= N || b >= N || e >= N) continue;
      const q = id(a, b, e); if (S[q] && lab[q] < 0) { lab[q] = c; st.push(q); }
    }
  }
  sizes.push(cnt);
}
const big = sizes.indexOf(Math.max(...sizes));
let removed = 0;
for (let s = 0; s < F.length; s++) if (S[s] && lab[s] !== big) { S[s] = 0; removed++; }

const M = N + 1, nodeId = new Int32Array(M * M * M).fill(0), nid = (i, j, l) => i + M * (j + M * l);
const nodes = [], elems = [];
const getN = (i, j, l) => { const q = nid(i, j, l); if (!nodeId[q]) { nodes.push([i * h, j * h, l * h]); nodeId[q] = nodes.length; } return nodeId[q]; };
for (let l = 0; l < N; l++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (S[id(i, j, l)])
  elems.push([getN(i,j,l), getN(i+1,j,l), getN(i+1,j+1,l), getN(i,j+1,l), getN(i,j,l+1), getN(i+1,j,l+1), getN(i+1,j+1,l+1), getN(i,j+1,l+1)]);

const side = NC * L, tol = h * 1e-6, faces = {};
for (const [name, ax, val] of [['X0',0,0],['X1',0,side],['Y0',1,0],['Y1',1,side],['Z0',2,0],['Z1',2,side]])
  faces[name] = nodes.map((p, n) => Math.abs(p[ax] - val) < tol ? n + 1 : 0).filter(Boolean);

const EPS = 0.005;
const w = [];
w.push('*Heading', `sheet ${TYPE} RVE L=${L} rho=${RHO} ncell=${NC} vpc=${VPC} (mm)`, '*Node');
nodes.forEach((p, n) => w.push(`${n + 1}, ${p[0].toFixed(6)}, ${p[1].toFixed(6)}, ${p[2].toFixed(6)}`));
w.push('*Element, type=C3D8, elset=LATTICE');
elems.forEach((e, n) => w.push(`${n + 1}, ${e.join(', ')}`));
for (const [k2, ids] of Object.entries(faces)) { w.push(`*Nset, nset=${k2}`); for (let a = 0; a < ids.length; a += 16) w.push(ids.slice(a, a + 16).join(', ')); }
let bound = null;
if (LOAD === 'shear') {
  bound = nodes.map((p, n) => (
    Math.abs(p[0]) < tol || Math.abs(p[0] - side) < tol ||
    Math.abs(p[1]) < tol || Math.abs(p[1] - side) < tol ||
    Math.abs(p[2]) < tol || Math.abs(p[2] - side) < tol
  ) ? n + 1 : 0).filter(Boolean);
  w.push('*Nset, nset=BOUND');
  for (let a = 0; a < bound.length; a += 16) w.push(bound.slice(a, a + 16).join(', '));
}
w.push('*Material, name=TI64', '*Elastic', '113763., 0.35', '*Density', '4.43e-09',
  '*Solid Section, elset=LATTICE, material=TI64', ',');
if (LOAD === 'shear') {
  w.push('*Step, name=SHEAR, nlgeom=NO', '*Static', '1., 1., 1e-05, 1.',
    '*Boundary', 'BOUND, 2, 3, 0.');
  for (const nodeNum of bound) {
    const z = nodes[nodeNum - 1][2];
    w.push(`${nodeNum}, 1, 1, ${(EPS * z).toExponential(6)}`);
  }
  w.push('*Output, field', '*Node Output', 'U, RF', '*Element Output', 'S, E',
    '*Node Print, nset=Z1, totals=YES, summary=NO', 'RF1', '*End Step');
} else {
  w.push('*Step, name=COMPRESS, nlgeom=NO', '*Static', '1., 1., 1e-05, 1.',
    '*Boundary', 'Z0, 3, 3, 0.', 'X0, 1, 1, 0.', 'Y0, 2, 2, 0.', `Z1, 3, 3, ${(-EPS * side).toExponential(6)}`,
    '*Output, field', '*Node Output', 'U, RF', '*Element Output', 'S, E',
    '*Node Print, nset=Z1, totals=YES, summary=NO', 'RF3', '*End Step');
}
fs.writeFileSync(OUT + '.inp', w.join('\n') + '\n');

const rhoAch = elems.length / F.length;
const stats = { type: TYPE, load: LOAD, L, rho_target: RHO, rho_achieved: +rhoAch.toFixed(4), threshold_t: +T.toFixed(5), ncell: NC, vpc: VPC,
  nodes: nodes.length, elements: elems.length, islands_removed: removed };
fs.writeFileSync(OUT + '_stats.json', JSON.stringify(stats, null, 2));
console.log(JSON.stringify(stats));
