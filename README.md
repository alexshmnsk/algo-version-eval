# Algorithm version evaluation: v1 vs v2 positional accuracy

A statistical comparison of two versions of a photogrammetry algorithm on simulated mission data: paired design, clustered standard errors, cluster bootstrap and a simulation-based validation of the method.

## Summary

On simulated data, v2 reduces positional error in forest by about 21% (95% CI 19.2% to 22.3%), above the 10% threshold, but increases positional error on meadow (4%) and steppe (5%). Recommendation: employ v2 for forest and keep v1 for meadow and steppe. A check on 500 simulated datasets shows that the method recovers the true effect without bias, and that its 95% CIs contain the true effect in 91% of cases (naive CIs: 69%).

## Question

v2 is assumed to be specifically designed for forest terrain.

1. Does it make sense to switch from v1 to v2? If yes, for which terrain?
2. Does the v2 effect depend on lighting and altitude?

**Metric:** relative change in positional error at check points, v2 vs v1.

**Decision rule:** v2 is adopted for forest if the lower bound of the 95% CI for the error reduction in forest is at least 10%. This is an assumed minimum for a meaningful improvement, rather than a figure provided by Farsight. The rule was fixed before the analysis and documented in `docs/design.md`.

## Data

- Simulated data with assumed parameters, not based on Farsight data.
- Unit of observation: check points, clustered within 150 missions (flights). Each mission includes 5 to 30 check points, about 2,515 points in total. Each point is processed by both versions from the same photos.
- Check points: ground points with known GNSS coordinates.
- Positional error: distance between a check point's GNSS coordinates (actual position) and its position in the 3D model produced by each version.
- Mission-level conditions: terrain (steppe / meadow / forest), lighting (bright / medium / dim) and altitude (300 to 1,000 m).
- Factors influencing positional error: mission-level conditions, mission- and point-level unobserved factors, version-specific noise at each check point, and a v2 effect that varies across missions.
- Data storage: SQLite, two tables (`missions`, `points`).
- Full data-generating process: `docs/design.md`.

## Method

- **Paired design:** d = log(err_v2) − log(err_v1). The conditions (terrain, lighting and altitude) and the mission- and point-level unobserved factors cancel out. What remains is the v2 effect, its variation across missions and version noise.
- **Log scale:** allows interpreting the effect as a relative change (errors are originally measured in metres). Logarithms turn multiplication into a sum, so the v2 effect becomes an additive term that a linear regression can estimate.
- **Regression:** d ~ forest_dummy; forest effect = Intercept + forest_dummy. The result is converted into a percentage via 1 − exp(·).
- **Clustered SEs by mission:** check points in one mission share a common mission-level variation in the v2 effect (w_m) and carry less independent information. Naive SEs are about 1.8 times too small. Clustering gives more accurate SEs and CIs, and clustering by mission protects against any shared mission-level component, even one we do not know about.
- **Cluster bootstrap:** the 150 missions are resampled with replacement 1,000 times, giving the SE and CI without a formula. Bootstrap SE 0.0103 vs clustered 0.0100; bootstrap CI 19.1% to 22.3% vs clustered 19.2% to 22.3%.
- **Modifiers:** d ~ forest_dummy + lighting + altitude, to test whether the v2 effect depends on lighting and altitude.

## Results

In forest, v2 reduces positional error by 20.8% (95% CI 19.2% to 22.3%). Even the lower bound is above the 10% threshold, so v2 is adopted for forest. The cluster bootstrap gives almost the same interval (19.1% to 22.3%).

On meadow and steppe, v2 increases positional error by about 4.2% and 5.0%, respectively, and the 95% CI lies entirely below zero.

Lighting and altitude do not change the v2 effect: the only nominally significant result (medium lighting, p = 0.033) disappears after a Bonferroni correction for three tests.

![v2 error reduction by terrain](reports/reduction_by_terrain.png)

**Recommendation:** use v2 only for forest missions; keep v1 for meadow and steppe.

## Validation

The analysis was repeated on 500 simulated datasets with a known true effect. The method recovers the true effect without bias.

![CI coverage, naive vs clustered SE](reports/coverage_comparison.png)

- Coverage of 95% CIs: naive SE 68.6%, clustered SE 91.4%
- Power of the decision rule: 100%
- False positives: about 5% for each modifier; at least one of three modifiers in 14.4% of datasets

## Limitations

- **Simulated data.** Parameters are assumed, not estimated from real data. In reality, conditions may be more numerous and more complex (e.g. mixed terrain, wind speed).
- **Errors are simulated directly.** Positional errors are generated as numbers, not computed from 3D-model coordinates, and the noise is exactly normal on the log scale. Real errors may have heavier tails (rare very large misses), which would call for re-checking the coverage.
- **Clustered SEs are slightly too small.** Clustered 95% CIs contain the true effect in 91.4% of simulations rather than 95%: with only ~50 forest clusters of unequal size, the clustered SE formula slightly underestimates the true SE (0.0089 vs 0.0099). This does not affect the decision, as the lower bound (19.2%) is far above the 10% threshold.
- **The 21% reduction is a geometric-mean reduction.** It is estimated on the log scale, so it describes the average ratio of v2 to v1 errors, not the change in the mean error in metres. Here the two are close, but in general they can differ.
- **The 10% threshold is an assumption**, not a figure provided by Farsight.
- **The decision rule was fixed before the analysis** and documented in `docs/design.md`, but this is not external preregistration.

## How to run

First install the libraries:

```bash
pip install -r requirements.txt
```

Then run the scripts in this order:

```bash
python src/db.py          # simulates the data and saves it to SQLite
python src/analysis.py    # main analysis and decision rule
python src/bootstrap.py   # cluster bootstrap
python src/validation.py  # 500 simulated datasets (takes about a minute)
python src/figures.py     # saves the figures to reports/ (run after validation.py)
```

`src/query.py` contains exploratory SQL queries and is optional.