# Parallel plan — 2026-11-25 (Claude + Antigravity)

Basis: `HANDOFF_NEXT_SESSION_20261125.md`. The NEW design is governed by the shell (SF 1.04), and peak stresses are mesh-sensitive.
There are two independent packages. They touch **different files**, and no original file is edited.

| Package | Owner | New file (only file touched) | Goal |
|---|---|---|---|
| A. Shell feedback in the optimizer | **Antigravity (agy)** | `LatticeOpt_20261125\run_bracket_opt_shellfb.py` | The optimizer also raises the shell SF, not only the core SF |
| B. Skin mesh convergence | **Claude** | `Desktop\Bracket_A_TopOpt_Ti64\03_abaqus\fusion_match\bracket_fusion_match_seed.py` | Show whether the shell and core peaks converge with the seed |

## Package A — steps (agy, file-only: agy cannot run shell commands)
1. Copy `run_bracket_opt.py` to `run_bracket_opt_shellfb.py`. Do not edit the original.
2. Output folder: `bracket_opt_shellfb_<set>`, so the old results are never overwritten. Keep the overwrite assert.
3. Add `SHELL_TARGET = 1.30` (SF numbers only; this is a design knob, not qualification).
4. In `solve_and_eval`, also return the per-element shell vM (`label -> mises`, set `SHELL_E`).
   Store the centroids of the shell elements, the same way `centroids` is built for the core.
5. In the iteration loop, compute `shell_hot` = shell elements with `sy_Ti64 / vM < SHELL_TARGET`. Ignore elements within 1.0 mm of the 4 fixed bolt-hole nodes, because those are singular.
   Add core elements within `SHELL_REACH_MM = 3.0` of any `shell_hot` centroid to `new_hot`, so they become Ti64 (the halo is applied after that).
6. Converge only when there are no core hot spots **and** no shell hot spots. Keep `range(1, 5)`, and add `range(1, 7)` only if needed.
7. Log the `shell_hot` count to `opt_history.json` on each iteration.
8. Python 2.7 only (Abaqus 2022 CAE). No f-strings and no new imports beyond what the script already uses.

## Package B — steps (Claude)
1. Copy the fusion-match script to `bracket_fusion_match_seed.py`. The seed comes from the env `FM_SEED` (default 1.0), and the output goes to `seed_<value>\`.
2. Add a local seed `SKIN_SEED = 0.5 * FM_SEED` on the outer faces, so the 2 mm skin gets more than 3 tets through its thickness.
3. Report the following per run: max U, shell max, shell p99.9, core max, element count and distorted count.

## How to simulate (the user runs these; Claude does not drive Abaqus)
```powershell
# A — from D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125  (~7-10 min)
$env:LATTICE_SY='new'; abaqus cae noGUI=run_bracket_opt_shellfb.py
```
```powershell
# B — from Desktop\Bracket_A_TopOpt_Ti64\03_abaqus\fusion_match  (1.0 ≈ 16 min; 0.8 ≈ 30+ min)
$env:FM_SEED='1.0'; abaqus cae noGUI=bracket_fusion_match_seed.py
```
```powershell
$env:FM_SEED='0.8'; abaqus cae noGUI=bracket_fusion_match_seed.py
```
Run A and B one after the other, not at the same time: both are 4-CPU jobs.

## Acceptance checks
- A: reactions are ±4000 N, the shell/core volumes stay within ±5 % of Fusion, and the shell SF goes up compared with the NEW run (1.039). Also report the mass penalty.
- B: shell p99.9 changes by less than 5 % between seeds 1.0 and 0.8. Then the peak values can be trusted; if not, report it as mesh-dependent.
- Afterwards: Claude reviews agy's diff and appends the results to `HANDOFF_NEXT_SESSION_20261125.md`.
