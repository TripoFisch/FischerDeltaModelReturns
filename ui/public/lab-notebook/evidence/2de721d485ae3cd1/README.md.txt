# Clifton Court Forebay across six earlier starts

[December's historical comparison](../canal_pump_views_20261231/README.md) suggested the Banks sensor might be better represented by the water withdrawn from the modeled pool. Six earlier starts contradict that result. **Keep the two forecasts separate and withhold a switch to the uncorrected pool.** The Sturgeon canal provenance repair is independent of this decision.

| Start in 2026 | Matched hours | Conductance RMSE, channels → pool (µS/cm) | Temperature RMSE, channels → pool (°C) |
| --- | ---: | ---: | ---: |
| 19 August | 333 / 336 | 71.38 → 77.84 | 1.685 → 1.764 |
| 3 September | 333 / 336 | 34.01 → 38.96 | 2.183 → 2.218 |
| 3 October | 332 / 336 | 137.00 → 143.62 | 2.795 → 2.808 |
| 18 October | 311 / 336 | 135.69 → 167.17 | 0.942 → 1.959 |
| 2 November | 313 / 336 | 115.92 → 147.80 | 1.760 → 0.892 |
| 19 November | 326 / 332 | 135.89 → 153.97 | 1.878 → 1.446 |
| **All matched hours** | **1,948 / 2,012** | **111.61 → 129.42** | **1.965 → 1.951** |

At the primary location the pool raised conductance error by 16%. Mean signed error changed from −26.01 to −27.27 µS/cm across the first two starts and from +122.33 to +147.52 across the other four. The October and November error is mainly an overestimate. Temperature bias improved, but the pool won only 33 of 82 daily blocks with at least 18 pairs. The adjacent segment reached the same decision at 1,945 hours. Neither comparison lost a matched hour in the isolated-jump sensitivity.

## What the experiment supports

* Each archive has both a salt restart and a thermal simulation. All clocks and five-minute Banks pumping agree exactly. The first five thermal histories include the McCormack-Williamson reservoir. Their forebay volumes can differ from the salt histories by up to 82,415 m³. Keep each variable on its own water history. On 19 November, all tested flow, volume and external input arrays matched. The channels at node 72 are 82, 217 and 232 in every run.
* Each comparison uses the concentration of the explicit pool or the mean of three connected channel estimates. The channel estimates themselves are volume means. Carry the concentration from the intake through the same aqueduct volume at the same pumping rate in both trials. Segment ID 6 is the nearest and ID 7 is the neighboring sensitivity. Suppress any departure before the issue. The last case has only 332 complete target hours.
* These are historical development starts. The private salt states precede the later [pump timing repair](../delta_pump_clock_20261230/README.md). These tests retain their original water. Historical weather can lack forecasts. The temperature and salinity results therefore measure sensitivity to changing the donor in those archives. Neither estimates current operational performance. Comparable DSM2 pool water at the same route and initialization was unavailable.
* The [DWR HBP station](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HBP) supplies both measured quantities. HBP was absent from the checked conditioning sites. The [sealed predictors](sealed.json) precede the [retained source receipts and scores](comparison.json). Only exact supplementary readings are used, with the same clocks, unit checks, exclusion flags and minimum daily size as the December experiment. The independently locked December forecast remains reserved.
* The criterion requires at least four starts with 80% matched coverage, both seasonal groups, lower combined RMS and absolute bias, lower RMS in both seasons, and wins for most eligible starts and days in each variable. Neither segment passed.

## Reproduce the checks

The public aggregate test needs only Python and reads the attached receipts. It reconstructs weighted RMS, bias, paired counts, day and start totals, seasonal comparisons and the decisions.

```sh
python -I tools/validation/canal_banks_seasons_20261231/review.py
```

For the original numerical runs, use the private salt archive and the [verified thermal inputs](../delta_heat_sources_20261230/README.md). Use a fresh private scratch directory. Run in the repository root with the trusted extension and Python environment. Keep the original sealed directory for the observation step. A new issue receipt has a different creation time. Replaying the private observations against the original seal must reproduce the saved report.

```sh
study=tools/validation/canal_banks_seasons_20261231
export PYTHONPATH=python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=2
mkdir "$scratch"
for day in aug19 sep03 oct03 oct18 nov02 nov19 lock
do
  python "$study/seasonal.py" "$day" "$salt" "$thermal" "$scratch"
done
python "$study/compare.py" "$sealed" "$original_cdec" "$scratch/recovered.json"
cmp "$study/comparison.json" "$scratch/recovered.json"
```

A new retrieval can include revisions. The collection helper checks the published seal and writes only to a fresh directory. The numerical solver archives and individual measured values stay private.
