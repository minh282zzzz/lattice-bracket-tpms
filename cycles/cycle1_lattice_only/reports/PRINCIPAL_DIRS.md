# Principal Stress Directions Summary

> Note: Uniaxial-dominated regions (`|s1| > 2 * max(|s2|, |s3|)`) are candidates for oriented anisotropic lattices.

## Analysis Metadata

- **ODB Folder:** `bracket_opt_latticeonly_new`
- **ODB File:** `iter6_graded_opt.odb`
- **Step / Frame:** `Load` / frame 1
- **Element Set:** `CORE_E` (instance:BR-1:CORE_E)
- **Core Elements Analyzed:** 76019
- **Top 10% Most Stressed Core Elements:** 7602 (von Mises >= 33.28)
- **Principal Stress Ordering:** Descending magnitude (`|s1| >= |s2| >= |s3|`)
- **JSON Output:** `principal_dirs_bracket_opt_latticeonly_new.json`

## Dominant Axis Histogram (Top 10%% Most Stressed Core Elements)

| Axis | Count | Share (%) | Histogram |
|------|------:|----------:|-----------|
| `x` | 723 | 9.51% | `##----------------------` |
| `y` | 0 | 0.00% | `------------------------` |
| `z` | 6879 | 90.49% | `######################--` |

## Alignment & Uniaxial Dominance

| Metric | Top 10%% Most Stressed | All Core Elements |
|--------|-----------------------:|------------------:|
| Mean `|cos|` alignment of `v1` | 0.8694 | 0.8523 |
| Uniaxial-dominated share (`|s1| > 2*max(|s2|,|s3|)`) | 77.58% (5898/7602) | 55.41% (42121/76019) |
| Mean stress triaxiality (`mean / Mises`) | 0.1764 | 0.0844 |

## Dominant Axis Histogram (All Core Elements)

| Axis | Count | Share (%) | Histogram |
|------|------:|----------:|-----------|
| `x` | 29614 | 38.96% | `#########---------------` |
| `y` | 3927 | 5.17% | `#-----------------------` |
| `z` | 42478 | 55.88% | `#############-----------` |
