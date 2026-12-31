# How well did issued forecasts match the gauges?

**Experiment forecast-evidence-20261231** · Cutoff 31 December 2026, 00:00 UTC. This is a retrospective evaluation of forecasts issued at the time. It does not estimate the performance of a new model version run against archived inputs.

[Original plan](plan.md) · [Observation protocol](observations-plan.md) · [Error bands fixed before scoring](BANDS.md) · [Observation matching and scoring](score.py) · [Audit](verify.py) · [Station and day results](sturgeon-observations.json)

## Findings

Every region had some paired evidence. Five regions had at least one location and variable with all 14 days measured. A single station cannot establish accuracy across a region. The four other regions had only shorter records beginning 26 December. Venice and Humboldt have boundary levels. The Mississippi–Atchafalaya archive has three flow gauges. The Bosporus has hourly changes at two regional proxies. Istanbul had no matched local changes.

| Region | Historical station × variable mappings | With predictions | With later readings | With at least one complete fortnight |
| --- | ---: | ---: | ---: | ---: |
| San Francisco Bay watershed | 101 | 93 | 93 | 63 |
| Delta detail within that watershed | 73 | 59 | 59 | 30 |
| Rhine–Meuse | 6 | 6 | 6 | 6 |
| Columbia | 1 | 1 | 1 | 1 |
| New York Harbor | 2 | 2 | 2 | 2 |
| Puget Sound | 1 | 1 | 1 | 1 |
| Mississippi–Atchafalaya | 3 | 3 | 3 | 0 |
| Bosporus | 3 | 3 | 2 | 0 |
| Humboldt Bay | 1 | 1 | 1 | 0 |
| Venice Lagoon | 1 | 1 | 1 | 0 |

## San Francisco Bay and its rivers

The complete Bay records are from 3–16 December, across six releases from 1.2.0 through 1.9.2. They include shared river and Bay outputs, which can incorporate external forecasts, and only the Sturgeon variant in the Delta. The following table includes the Delta once. Every variable has its own set of sites and starts.

| Variable | Stations | Pairs | Distinct readings | Inside a stated distance | Median station RMSE | Day 1 → 14 RMSE |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Flow | 20 | 49,721 | 11,395 | 38,631 within 10 m³/s | 6.61 m³/s | 3.67 → 18.63 m³/s |
| Salinity | 4 | 9,046 | 2,148 | 2,596 within 1 PSU | 2.54 PSU | 2.28 → 2.84 PSU |
| Conductivity | 23 | 51,890 | 12,009 | 35,520 within 100 µS/cm | 81.45 µS/cm | 49.88 → 135.18 µS/cm |
| Temperature | 16 | 37,392 | 8,291 | 31,044 within 1 °C | 0.74 °C | 0.36 → 1.12 °C |

Flow magnitude matters. Among 47,194 pairs with nonzero measured flow, 24,098 were within 10% of the absolute reading. Relative differences become very sensitive near zero. The Delta's two salinity gauges had only 10 of 4,528 pairs within 1 PSU and 722 within 2 PSU. At day 14 the Delta median error in salinity was 2.99 PSU and the median flow error was 57.01 m³/s.

The missing watershed predictions were at USGS discharge sites 11447650 and 11303500, and CDEC conductivity sites CLL, GZL, HUN, MAL, MRZ and PCT. A historical mapping in a database is no guarantee of coverage in the currently released model. The coastal buoy, native Delta temperature and five sediment estimates from turbidity have only partial coverage. No issued Bay water-level series was in this ledger. A separate tide reconstruction cannot fill this gap.

## Selection and units

1. Use the last 30 days of verified issues. Each UTC half day contributes the first archived release that predicted a given source, site and quantity. Select before checking for observations. Retain earlier releases after supersession. A verified time is the successful publication receipt, or a conservative sighting of the live public version for supplemental tidal archives. Omit reconstructed rainfall-driven discharge, recovered tidal issues, unverified cycles, hindcasts and trial variants.
2. In the Bay ledger, the Sturgeon variant (`live:ours`, metadata `version=ours`) archives only Delta points. Its shared river, Bay and coastal predictions are recorded under `live`. Exclude all `live` Delta predictions from this report. Nine temperature gauges have both Delta and shared reach mappings. Count each source, site and quantity once per UTC half day, taking the first publication, preferring native Delta on exact time ties. The Delta detail filters to native points before choosing its issue. Never add it to the watershed counts.
3. Match only model targets and finite readings strictly after publication and at or before cutoff. Use the ledger's nearest-reading rule within 30 minutes, with the earlier reading resolving equal distances. Omit ambiguous duplicate predictions. If one reading could check two targets of the same issue, keep its closest target, earlier on a tie. Supplemental tide and flow checks require exact times. A one-hour change requires two forecast and observation times, both after release and the source clock. Sediment concentration uses the station-specific conversion of turbidity and is indirect. Sensor errors, corrections, sampling depths and cross-section effects remain possible. The stored record may include revised measurements.
4. Lead day 1 ends 24 hours after publication. Day 14 covers more than 312 through 336 hours. Require 336 elapsed hours and at least one matched pair in each of 14 days at the same station for one complete issue. Separate partial histories, including older issues with gaps, from that group. A complete issue does not imply every possible sample exists.
5. Compute the root mean square error (RMSE) over all pairs for each station, then take the median among stations by quantity. Day-specific errors use just that day. Hits count individual forecast–measurement pairs within each inclusive band. A miss is the remaining paired count. The rolling ledger samples hourly for 48 hours from nominal issue, then every six hours. Early leads consequently carry more weight in all-pair results. Several forecasts can predict the same observation, so neither pairs nor overlapping launches are statistically independent. Count unique site and reading times separately. Error bands describe observed differences. They do not establish a universal pass criterion or instrument uncertainty.

## What changes when we compare with DSM2?

[Delta comparison](experiment.md) · [Daily summary](daily.csv) · [Station checks](stations.csv) · [Comparison data](delta.json) · [Comparison script](delta.py) · [Independent checks](verify_delta.py)

The matched Delta comparison uses the existing daily protocol. It includes only paired measurements from compatible archives, with the first eligible release per nominal UTC issue date and at least one match in every lead day. The observation-only report uses the first publication per half of a UTC day and deduplicates readings within each issue. Their samples and errors can differ. A separate test of holding the last recorded value requires that reading to have been captured at issue time.

The original protocol referred to established acceptance thresholds. No universal pairwise threshold applied. A supplement registered before computing errors added descriptive distances only. It also set the half-day rule for observation reporting. The existing daily rule was kept for comparisons. These choices enable comparison of the error distribution without assigning an overall pass grade.

## Reproduction and decision

Use an offline snapshot of the nine archived forecast ledgers, the observation store and four supplemental tidal archives. The matching functions and regional definitions used here come from revision `43b0803e5b0e95b70f8a76fcab9ad77034dc026a`. The original snapshot passed SQLite integrity checks. The observation report was also reproduced at revision `5cd053e6479aef86836969e7e7980d6aa7c16502`. Rolling operational databases can change after cutoff.

```sh
evidence=tools/validation/forecast_evidence_20261231
cutoff=2026-12-31T00:00:00Z
export PYTHONPATH=python
python "$evidence/test_score.py"
python "$evidence/verify.py" "$evidence/sturgeon-observations.json"
python "$evidence/verify_delta.py"
python "$evidence/score.py" "$STORE" regions "$OUT/sturgeon-observations.json" --as-of "$cutoff"
python "$evidence/verify.py" "$OUT/sturgeon-observations.json"
python "$evidence/delta.py" "$STORE" regions "$OUT/paired" --as-of "$cutoff"
```

Use the repository root and its Python environment. Set `STORE` to the frozen archive root and `OUT` to an existing empty directory for this cutoff. The observation report and comparison can read the same snapshot. The comparison uses the [complete fortnight matcher](../forecast_horizons/score.py) and creates `daily.csv`, `stations.csv` and `sturgeon-dsm2.json` in the paired directory. This last file adds gauge names and each site's DSM2 error as the fifth sample field to the archived comparison format. It requires a common reach time, publication clock and source run identifier. If the archived models no longer match or the needed coverage is missing, review support before presenting the comparison. The frozen check of the station CSV is specific to this study's dates and counts.

For a rolling update, choose the most recent completed UTC half day, at 00:00 or 12:00, and preserve a separate output for every cutoff. The historic head-to-head comparison continues to select one start per UTC date. A second update need not change its results.

The verifier rebuilds counts, median and pooled station errors from the daily rows. It checks all nine regions, the Delta, distinct check counts and complete support by station. SHA-256 of the frozen results is `a1274e6927a7a8c05a7a204782c121deaac4db075c84b874030517679b210b69`.

Retain the descriptive report. No forecast model was fitted, selected or promoted. Save each report separately at the two daily cutoffs for longer-term tracking. A fair comparison of model changes requires captured issue-time inputs and later observations kept separate.
