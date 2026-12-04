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
each issue's SHA-256 directory. The adapter preserves native QINE column order
with zero-based positional member IDs, including missing values, and converts
thousand cubic feet per second to m³/s. It derives the roster size from the
file and rejects inconsistent QINE roster sizes across its points. Positions
are not historical years or GEFS member numbers.
[CNRFC hourly archive](https://www.cnrfc.noaa.gov/ensembleHourlyProductCSV.php)

The source documents conflict. The hourly index captured on 3 December 2026
still labels 44 columns as 1980–2023. The October 2026 edition of
[HEFS at CNRFC](https://www.cnrfc.noaa.gov/documentation/hefsAtCnrfc.pdf)
(PDF pages 7 and 17) instead describes WY2027 as 44 members, 1982–2025, after
removing 1980 and 1981. The CSV itself contains no year header. Version 2
therefore records `historical_years: null`, the unresolved WY2027 conflict, and the
URL, version, retrieval date and SHA-256 of both evidence snapshots. A changed
count alone cannot establish which years the provider used. For issues outside
WY2027 (1 October 2026 through 30 September 2027), metadata states only that
historical years are not encoded in the CSV; it does not apply this conflict
to another vintage.

Existing SHA-256 archives and receipts remain readable without modification.
Their values and order are unchanged. Version 1 reports and NPZ files labelled
positions as `member_years`; that label must not be used as weather provenance.
New version 2 NPZ files use `member_ids` and explicit identity metadata. There
is deliberately no `member_years` alias with invented years.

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
`member_ids`. The handoff trajectories have no collocated verification
gauge in this experiment. [Proper scoring rules](https://doi.org/10.1198/016214506000001437)

`readiness.json` (also embedded in `scores.json`) separates the requested
duration from its time origin. `nominal_forecast_ready` checks support through
issue +336 h. `elapsed_forecast_ready` and `joint_forecast_ready` additionally
require all declared inputs and outputs through availability +336 h, including
the final hourly interpolation bracket for an off-hour receipt. Both endpoints
are explicit. `nominal_window_remaining_hours` describes only how much of the
original nominal window remains after publication. An archive delivered at
+335 h with a +336 h tail cannot claim fourteen days of usable forecast.
An expired nominal window is a nominal-only failure: complete inputs through
availability +336 h can still support a full elapsed forecast, while the old
nominal outcomes remain ineligible for prospective verification.

Readiness schema version 2 records each native/routed/meteorological/operation
input's support, the first missing hour and incomplete member rows. A later
complete row cannot conceal an earlier gap. It requires at least two members
for probabilistic readiness while permitting singleton source inspection. That
minimum is a structural check, not evidence of calibration. Readiness concerns
the declared inputs and documented linkage, not physical adequacy or calibrated
skill; callers must declare every required input and use distinct native/routed
names so one series cannot overwrite another.

Verification keeps all **336 nominal hourly targets**, including all **24
day-14 targets**, in its denominator. `eligible_pairs`/`day14_eligible` identify
prospectively available targets separately. `prospective_complete` can describe
a completely covered eligible subset; it never makes partial nominal coverage
fully verified. Observation selection uses the scorer's nearest-first rule,
then rejects an observation already known at availability. `native_outcomes`
uses each source's own availability; `outcomes` uses the latest declared input
availability for joint comparisons. Observations after a forecast's tail cannot
count as verified forecast pairs. Every outcome record identifies its cutoff.

The default report is **incomplete**: Lower support ends at +264 h, routed
handoff at +252 h, atmospheric forcing is shared rather than joint, and no
336-hour Keswick operation or regulated American River release is supplied.
The existing routed calculation uses downstream forecasts and is a
reconstruction comparator, not an independent causal forecast. The handoff
also lacks collocated verification observations. None of these conditions is
resolved by repeating a terminal value.

## Official source checks, 3 December 2026

The 19 November 12Z, 2 December 18Z and 3 December 12Z Lower group archives each
have 265 hourly rows (+264 h). Current individual Verona and Freeport CSVs
also have that horizon; switching download format does not recover day 14.
The [daily archive](https://www.cnrfc.noaa.gov/ensembleProductCSV.php) omits the
Lower group and represents unregulated flow, so it cannot replace these
regulated downstream flows. The [national HEFS API](https://water.noaa.gov/about/api)
documents a ten-day horizon. The public [NetCDF inventory](https://www.cnrfc.noaa.gov/netcdfInfo.php)
lists weather grids, not a documented member-indexed MEFP forcing archive.

The November 19 Feather/Yuba and American archives have 721 rows (+720 h).
[Feather/Yuba definitions](https://www.cnrfc.noaa.gov/documentation/FeatherYuba_definitions.pdf)
identify regulated Gridley, Marysville and Camp Far West outflow. The
[American definitions](https://www.cnrfc.noaa.gov/documentation/American_definitions.pdf)
identify Folsom inflow and local flow to Natoma, not a full-horizon downstream
reservoir release. A defensible extension still needs regulated release,
tributary/local contributions and a tested causal route.

HEFS's 14-day precipitation/temperature ensembles are statistically conditioned
and Schaake-shuffled. Historical weather alone does not reproduce those
forcings. Joint weather requires provider mapping or a documented common
meteorological forcing, a reference and evidence digest, explicit one-to-one
member links, and actual complete forcing rows. Ordinal year-to-GEFS pairing
is rejected. Manifest keys use canonical decimal strings so they round-trip
through JSON. Numeric provider member zero is valid; ambiguous aliases,
collisions, missing IDs and invalid IDs are rejected. Obtaining linked forcings
remains an external prerequisite.

## 19 November 2026 issue results

The version 2 replay reproduced all 34 saved trajectory/time arrays bit for bit,
and every site score and matched support value was unchanged. See the
[readiness snapshot](results/2026111912-readiness.json) and
[numerical comparison](results/2026111912-numerical-comparison.json).
Readiness remains incomplete; Lower has no day-14 forecast pairs even though
its gauges have day-14 observations.
The final readiness metadata was refreshed from these same arrays and the
same immutable observation snapshot. All ten raw/shared site score dictionaries
were recomputed identically using the shared observation matcher. Metadata
records its source hashes separately from the original routing source hashes;
the 44 targeted Linux tests passed after the review corrections.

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
