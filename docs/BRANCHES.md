# Branches

| Branch | Purpose |
|---|---|
| `main` | Stable, presentable state. Only receives merges from `dev`. |
| `dev` | Integration branch. Topic branches merge here first. |
| `fix/printability-audit` | Replace the grid-limited wall and throat measurement. |
| `fix/lattice-builder-guards` | Restore wall, density and removed-voxel checks in the 10 mm builder. |
| `fix/portable-paths` | Replace workstation paths with configurable ones. |

## Work cycle

```bash
git switch fix/printability-audit      # pick the topic branch
git add -A
git commit -m "Describe the change"
git push

git switch dev                         # merge into integration
git pull
git merge --no-ff fix/printability-audit
git push

git switch main                        # release when dev is checked
git pull
git merge --no-ff dev
git push
```
