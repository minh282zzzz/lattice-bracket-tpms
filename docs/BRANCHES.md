# Branches

Branch names follow `<category>/<topic>`:
`feature/` new capability, `fix/` bug fix, `refactor/` no behaviour change, `docs/` documentation and figures.

| Branch | Category | Purpose | State |
|---|---|---|---|
| `main` | release | Stable, presentable state. Only receives merges from `dev`. | permanent |
| `dev` | integration | Topic branches merge here first. | permanent |
| `docs/readme-figure-gallery` | docs | Figures of each code stage and the README gallery. | open |
| `refactor/env-var-paths` | refactor | Workstation paths replaced by environment variables. | open |

Merged topic branches are deleted after merging (their commits stay in `main`):
`fix/printability-audit` (wall-thickness measurement, grid convergence index).

Planned, not started: `fix/lattice-builder-guards` — restore wall, density and removed-voxel checks in the 10 mm builder (Known issue 2 in the README).

## Work cycle

```bash
git switch -c fix/<topic> dev          # new topic branch from dev
git add -A
git commit -m "Describe the change"
git push -u origin fix/<topic>

git switch dev                         # merge into integration
git pull
git merge --no-ff fix/<topic>
git push
git push origin --delete fix/<topic>   # hide the merged branch

git switch main                        # release when dev is checked
git pull
git merge --no-ff dev
git push
```
