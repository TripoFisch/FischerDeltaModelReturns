# What stored the last of the New Hope flood?

A partly flooded field contains useful information, but **the photographs cannot separate delayed water from the banks from uncertainty in identifying water**. On the same clear March and April pixels, changing the Landsat water flag moved one estimate of net loss by 0.27 m³/s. In that same fit, adding delayed return from a one metre soil layer moved it by 0.10 m³/s. Neither gives an actual pumping record.

This is a repeat use of the public [1986 New Hope event](../new_hope_events_20261230/README.md). The [forward comparison](../delta_flood_front_20261230/README.md) provides frozen source receipts, geometry, corrected coordinates, the earlier comparison rates and original scores. [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) terrain is independent of the 1986 optical water classification but dates from a different period. The active land mask excludes mapped water. It contains 311,026 terrain samples inside 3,024 reporting cells. Historical subsidence, active ditches and the original shoreline can differ from today's map.

## How we kept later pictures out of the calculation

Use two earlier Landsat 5 views on alternating roughly kilometre-square training tiles. Swap tiles and repeat. Only the other tiles on the following broad view contribute to each score. The first issue uses 14 and 21 March, the second uses 21 March and 6 April, the last uses 6 and 22 April. The corresponding tests are 6 April, 22 April and 8 May. Use actual elapsed seconds. Leave out the disputed 30 March view. These dates have been studied before. This is a diagnostic of one flood, with no untouched confirmation event.

Compare either an earlier net loss extrapolated forward, floored at zero, or a constant scale of 300 ft³/s (8.50 m³/s). That rate comes from an already studied [later event report](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=2435#page=46). It was already known to be close to the inferred April loss. Neither branch uses a record of 1986 pump operations. No observed rain, subsurface discharge or independent stages are imposed.

## Soil and surface water

The [instantaneous](soilwater.md) and [delayed](delayedreturn.md) tests alter storage without adding a second sink. Let V(h) be the direct sum of positive water depths above the surveyed ground, multiplied by sample area. For active soil thickness D the integral V(h+D) − V(h) is saturated layer volume before applying the drainable fraction. Each column contributes between zero and D metres. Remove its value at the lowest terrain elevation to count only mobile storage. Add the result times the fraction to V for instantaneous exchange.

For delayed exchange, start in equilibrium at each first image and let the mobile bank store relax to its target between earlier images. Assume linear change in inferred level for that earlier interval. Use the exact exponential response to each midpoint target. In the forward interval return only excess storage towards the target at the start of a step. Cap return by current demand and cap the single withdrawal by combined supply. The water surface never rises in this limit and water can remain in the bank when the visible ground is dry. This excludes later refill and horizontal groundwater gradients. Reporting intervals are independent restarts.

The [implementation](layer.py) and [comparison](trial.py) use illustrative depths of 0.25, 1 and 2 m, fractions 0.05, 0.15 and 0.30, and return times of 1, 7 and 28 days, alongside instant exchange and the zero soil control. These values were never measured at New Hope. [Paired counts](paired.json) are ordered by majority and then by at least 90% water, with April 6, April 22 and May 8 in each group. The [detailed records](hydrology.json) distinguish mobility from removal.

| Water available at fixed removal | Majority errors on 6 April | 22 April | 8 May | 90% errors on 22 April |
| --- | ---: | ---: | ---: | ---: |
| Surface alone | 98 | 153 | 10 | 140 |
| 1 m and 15% instant | 105 | 267 | 10 | 283 |
| Same, seven-day return | 104 | 206 | 10 | 240 |
| Same, 28-day return | 99 | 167 | 10 | 187 |

There were 2,755, 3,024 and 3,024 scorable cells respectively. With the earlier removal estimated separately, the 28-day example reduced 22 April majority errors from 172 to 158 while increasing strict errors from 172 to 215. Going from three hours to 45 minutes changed 46 of 648 paired counts, at most three cells per comparison. Individual predicted levels differed by up to 2.09 cm. No parameter combination met the full conditions.

## Fractional area, spatial gradients and sensor uncertainty

- [Partial cells](fractions.md) use every eligible pixel to estimate the fraction wet. Fit one equivalent elevation matching the sum of those fractions to terrain, giving each cell one vote and its sampled land elevations equal weights within the original footprint. Keep actual survey areas when computing volume. [Calculation](shoreline.py) and [results](fractions.json) show the fixed-rate 22 April majority error fell from 153 to 148. Mean absolute error in fractional coverage fell from 5.20 to 5.17 percentage points. One half still failed the combined test.
- [Tilt](tilt.md) treats the receding surface as a plane. Estimate a common direction from partial cells after removing each earlier date's mean height and position. Use the elevation midpoint surrounding the rounded wet rank when internal to sampled land, cap slope at 10 cm/km and recompute earlier storage. [The calculation](orientation.py) conserves the same final volume for the learned, decaying, flattened and reversed orientations. [Results](tilt.json) show both spatial halves got worse on 6 April with a retained slope and fixed removal.
- [Bounded fits](censor.md) add fully wet and dry fields as one-sided constraints. [The fitted plane](bounds.py) minimizes Huber loss beyond an admissible interval with a 10 cm transition scale. Solve for two nuisance intercepts and one common gradient, then reset heads by area. For the 20 point allowance, [results](censor.json) improve fixed-removal fraction errors on both halves on 22 April, but both halves lose on 6 April. Apparent gradients may reflect terrain and optical bias.
- [Matched pixels](maskloss.md) compare two [Landsat quality flags](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) on identical clear support. [Cross testing](flags.py) uses majority, strict, fractional and delayed-return methods under ordinary and complete pixel coverage. The two masks share the sensor. The [comparisons](masks.json) overlap and are not 16 independent events.

No method passed every predeclared test. None changes the model, website or official forecast. The next discriminating data would be paired field water levels and groundwater levels with independently timed outlet discharge.

## Reproduce offline

Use the project Python environment with NumPy, SciPy, rasterio, pyproj and the original public EVENT cache as described in the forward comparison. The cache needs the additional LEDAPS quality files at 21 March, 6 April and 22 April. No retrieval, model build, live gauge store or new protected dates are needed. Run from the repository root with assertions enabled and scratch outside the repository.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=tools/validation/delta_flood_storage_20261230
REPEAT=$(mktemp -d)
for task in trial shoreline orientation bounds flags; do
    python "$D/$task.py" "$EVENT" "$REPEAT"
done
python "$D/verify.py" "$REPEAT"
```

The [checks](verify.py) compare all six reports byte for byte before verifying conserved volumes and score conditions. The [receipt](verified.json) records script, design and report hashes. Exact floating point reproduction requires compatible versions of the numerical libraries. Numerical tolerances describe internal closure only.
