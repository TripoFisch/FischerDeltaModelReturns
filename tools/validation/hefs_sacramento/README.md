# Sacramento HEFS archive replay

Run with the runner Python environment and an observation snapshot. By default
the experiment retrieves the 19 November 2026 12 UTC issue and evaluates it
through 3 December 12 UTC.

```sh
PYTHONPATH=python python tools/validation/hefs_sacramento/run.py \
  regions/sf-bay-delta /path/to/observations.sqlite /path/to/replay
```

Use `--selected /path/to/replay/selected-archives.json` to reopen the exact
archive revisions. The original ZIP and first local receipt are kept under
each issue's SHA-256 directory. CNRFC documents the hourly CSV's trace
identity and order as 1980 through 2023 and its discharge units as thousand
cubic feet per second. Published CSVs preserve trace order across station
columns and forecast hours. The adapter converts discharge to m³/s and
keeps each trace column, including missing values.
[CNRFC hourly archive](https://www.cnrfc.noaa.gov/ensembleHourlyProductCSV.php)

The default evaluation treats the archived HTTP Last-Modified timestamp as
evidence of when that archive object existed at the source. Choose
`--availability receipt` to enforce the actual local fetch timestamp. Both
timestamps are in the report with the nominal issue. A replay can recover
native archived member forecasts and later observations, while the first
receipt into the original runner and historical observation revisions
remain unavailable.

The baseline holds the latest measured flow within six hours of the nominal
issue. The raw HEFS and both routed cases use the same member labels, matched
observations and threshold definitions in their joint comparison. The free
routing run uses unadjusted HEFS after the shared pre-origin history. The
anchored run tapers the observed–HEFS boundary offset over 24 hours using the
runner's existing forecast extension. At Keswick both runs hold pre-origin
measured release. The most recent sample through issue initializes each
boundary, including readings between grid steps. Channel geometry and power
laws use field measurements timestamped before issue. The Sacramento reach
is routed through its configured gauges up to Freeport, with a separate
discharge output at the Delta handoff. The flow equations use a shared
weather condition, with no atmospheric input to this calculation. A coupled
ensemble requires a documented map of linked provider members.

Routing uses the common contiguous interval with all 44 traces available at
the five CNRFC gauges. Verification stops earlier at any probe whose forward
use of downstream forcing would extend beyond that interval. Missing
observations or values leave the corresponding target out of the matched
score. The archive's Upper and Lower files can have different lengths.
The raw Upper gauge scores retain their longer native support separately.

`scores.json` contains matched coverage, empirical CRPS, central 80%
interval coverage and width, and Brier scores for discharge at or above the
requested thresholds. Defaults of 500, 750 and 1,000 m³/s are diagnostic
flow levels. Per-day and exact-hour support refer to nominal issue lead;
elapsed ranges account for the availability cutoff. `member-trajectories.npz`
contains time arrays and discharge matrices with member columns indexed by
`member_years`. The handoff trajectories have no collocated verification
gauge in this experiment. [Proper scoring rules](https://doi.org/10.1198/016214506000001437)

## 19 November 2026 issue results

Both archives contained 44 traces. The Upper product contained 721 hourly
rows through +720 h. Lower contained 265 rows through +264 h. Their HTTP
Last-Modified times were 16:12:57 and 16:49:58 UTC on 19 November. The local
fetch on 3 December followed the outcome window. The comparisons use source
archive timing as the availability proxy for this historical replay.

| Gauge | Raw pairs | Raw maximum nominal lead, h | Raw / persistence CRPS, m³/s | Raw 80% coverage |
|---|---:|---:|---:|---:|
| Bend Bridge | 332 | 336 | 34.73 / 89.81 | 59.9% |
| Colusa | 332 | 336 | 66.01 / 55.27 | 37.7% |
| Wilkins Slough | 332 | 336 | 63.78 / 45.14 | 35.8% |
| Verona | 260 | 264 | 106.97 / 69.18 | 40.8% |
| Freeport | 260 | 264 | 119.63 / 109.61 | 38.8% |

At nominal hours 313–336 the Upper sites had 24 outcomes each. Raw and
persistence CRPS were 17.65 / 94.32 m³/s at Bend Bridge, 31.00 / 34.13 at
Colusa and 29.73 / 14.18 at Wilkins Slough. All three raw central intervals
covered all 24 outcomes, with average widths of 305–360 m³/s.
The last nominal hour was 331.78 elapsed hours after Upper archive modification.

The five routed gauge comparisons had 224–260 matched timestamps per site
and covered actual nominal maxima of 228–264 h. Both routed cases reached
+252 h at the Delta handoff. Anchoring changed matched mean CRPS by at most
0.121 m³/s relative to free routing. At the 500 m³/s threshold the raw
ensemble's Brier score exceeded persistence at all five sites, including
Verona with 17 observed exceedances and Freeport with 58. The 750 and 1,000
m³/s thresholds had no observed exceedances in this issue. These are
event-specific hindcast results with meteorological ensemble uncertainty,
held Keswick operations and revised gauge observations.
