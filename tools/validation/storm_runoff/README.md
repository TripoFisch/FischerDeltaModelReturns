# Diagnose storm runoff before changing its losses

This is a bounded structural follow-up to the two existing
[Dry Creek rain ablations](../../../docs/quality/rain-input-ablation.md).
Their outcomes were already known when this plan was written. The new
[plan](plan.toml) specifies the counterfactual and scoring rules before its
results are calculated; it is not an independent forecast validation.
Production runoff, source priority and the previous experiments remain intact.

## Measured result

The [diagnostic report](results/diagnostic.json),
[hourly trajectories](results/trajectories.json),
[independent analysis](results/analysis.json) and
[compute receipt](results/receipt.json) preserve the completed run. It used
40.5 milliseconds of CPU and 11.1 MiB peak memory on the new server under a
one-CPU/two-GiB limit. All 23 model/cohort RMSE values were independently
recomputed from the saved trajectories.

Holding the MRMS event partition fixed changes full generated runoff volume
by only **1.86%** in the first window and **0%** in the second. Thus the reset
interaction is real but does not explain the principal error. Complete-tail
unit-hydrograph water conservation passes; no unit or area defect was found.

| Nov 29–Dec 3, same 96 observed hours | Total-flow RMSE, m³/s | Covered storm-excess volume, million m³ |
| --- | ---: | ---: |
| Observed | — | 0.0195 |
| Pre-origin flow persistence | 0.0958 | 0 |
| Raw NWM analysis | 0.4337 | 0.1662 |
| CN with Stage IV | 3.0850 | 0.6354 |
| CN with native MRMS | 4.5856 | 0.7611 |

NWM substantially improves on CN here but remains worse than persistence.
With complete 72-hour NWM antecedent support, only 61 hours remain; NWM's
storm-anomaly rule is zero throughout that cohort and equals persistence.
That does not demonstrate successful prediction of a storm response.

The strict gauge rule retains 73 of 120 hours in the first window, compared
with 75 in the earlier three-reading test. No nonempty raw qualifiers were
found, so estimated-value screening does not explain these particular scores.
The second window has all 96 hours but **its observed peak is at the window
edge**. Therefore neither window validates the complete peak or recession.
Even complete observation coverage is not a complete storm hydrograph.
No candidate is promoted from these results.

## Questions and fixed comparisons

The configured area is 842.9 km², compared with 324 square miles (839.16 km²)
reported by [USGS 11329500](https://waterdata.usgs.gov/monitoring-location/USGS-11329500/).
That roughly 0.45% difference cannot account for the previously observed
order-of-magnitude volume excess. CN 77, its implied retention, the 7.9-hour
lag, unit conversions and 24-hour dry-gap rule are held fixed.

The four CN cases use Stage IV daily rain, MRMS daily rain, native hourly
MRMS, and native hourly MRMS with the daily MRMS event partition held fixed.
The last case is a diagnostic control: it isolates the event-reset effect
from the temporal placement of rain. It is not a suggested production rule.
All cases retain the same ten days of antecedent Stage IV forcing.

Daily spreading can bridge a real dry interval and merge rain into one CN
event. Because the CN runoff-depth equation is nonlinear, that can change
generated water as well as its timing. The diagnostic traces every event's
rain, runoff and retained/abstracted depth, then checks that the unit
hydrograph conserves generated water when its complete zero-rain tail is
included. It separately reports water before, within and after the scoring
window. These accounting terms are model quantities, not measured infiltration.

Persistence holds the median gauge flow from the preceding 24 hours, using
at least 18 supported hours. It represents zero new storm flow. CN direct
runoff is added to that fixed base for total-discharge scoring. Archived NWM
total analysis is also compared where available. Its production storm-anomaly
rule is evaluated only when all 73 native hourly samples needed for the
current value and trailing 72-hour minimum are available. Partial NWM support
has its own common comparison cohort and is never filled or used to claim
a complete storm volume.

## Input and verification support

`prepare.py` reads existing frozen archives without provider requests. It
re-decodes Stage IV and verifies every MRMS native-file checksum against the
old report; the MRMS areal means are the saved decoder outputs. Both retain
at least 80% valid area-cell coverage at every interval, including zeros.
The compact input carries native timestamps, source hashes, original USGS
quality fields, catchment parameters and the NWM parent-archive fingerprint.

Scoring requires four distinct valid quarter-hour gauge samples per hour.
Nonempty USGS qualifiers, missing native steps and invalid values are excluded.
Provisional status alone is retained and identified. Every predictor within
a comparison shares exactly the same observation hours. No post-origin gauge
value enters the baseline or predictions. Covered volumes are sums of hourly
means on those shared hours; missing hours are not bridged. Any gap censors
full-window peak/recession comparisons; tied/edge peaks and absent half-peak
recessions remain censored separately. The original broader three-sample
cohort remains archived rather than being silently replaced.

These are known-future-rain hindcasts. NWM analysis is a strong source-model
comparator, but its independence from assimilated measurements is not assumed.
The standalone CN result is not the published virtual-gauge output where a
measured flow or NWM has higher priority.

```sh
PYTHONPATH=python python tools/validation/storm_runoff/prepare.py \
  --region regions/sf-bay-delta --archives FROZEN_MRMS_EXPERIMENT \
  --usgs ORIGINAL_USGS_JSON --nwm FROZEN_NWM_SUBSET_JSON \
  --plan tools/validation/storm_runoff/plan.toml --output NEW_DATA_JSON
PYTHONPATH=python python tools/validation/storm_runoff/run.py \
  NEW_DATA_JSON NEW_OUTPUT --plan tools/validation/storm_runoff/plan.toml
```

The focused tests verify native observation coverage, flag handling, matched
cohorts, event-partition sensitivity, complete-tail water conservation, timing
censoring, and unchanged predictions when future verification values change.

## Concrete next physical comparison

The current fallback restarts an event runoff equation; it has no continuous
soil-water, evapotranspiration or percolation state. USACE classifies SCS CN
as an event method and provides continuous loss methods with explicit soil
storage and evaporation. This supports testing a continuous loss process,
but does not establish that one particular parameter set will improve Dry
Creek. [HEC-HMS loss-method guidance](https://www.hec.usace.army.mil/confluence/hmsdocs/hmsum/latest/subbasin-elements/selecting-a-loss-method).

A first bounded candidate is a deficit-and-constant soil store, retaining
the existing routing so the loss change is identifiable. Its explicit inputs
are initial and maximum deficit in millimetres, infiltration/percolation rate
in mm/hour, directly connected impervious fraction and evapotranspiration.
Initial moisture must be an absolute pre-origin state, not a seasonal
percentile substituted for storage. Each step must close precipitation minus
runoff, ET and deep loss against storage change. The implementation must not
reset that storage merely because 24 dry hours elapsed.
[HEC-HMS deficit-and-constant formulation](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/deficit-and-constant-loss-model).

Before running that candidate, obtain catchment soil textures and profile
depths, declare a published texture-to-hydraulic-parameter lookup, and retain
its uncertainty. Add mapped connected impervious area and supported ET.
USACE's gSSURGO workflow treats texture-derived hydraulic values as initial
estimates requiring calibration and validation; they are not exact watershed
effective parameters. Any calibration must use separately declared training
events and catchments. Neither the two already-inspected windows nor the
failed 130-storm SMAP-percentile mapping may set a correction multiplier.
[gSSURGO parameter-estimation guidance](https://www.hec.usace.army.mil/confluence/hmsdocs/hmsguides/applying-loss-methods-in-hec-hms/formatting-gssurgo-data-for-use-within-hec-hms).

Channel transmission loss remains a separate hypothesis. It needs an upstream
and downstream water ledger or independently constrained bed exchange; a
catchment residual must not be renamed measured channel loss. Promotion needs
matched improvements over persistence and NWM in volume, crest and recession
across independently scored wet/dry events, with no compensating storage drift.

Relevant issue lineage is #116 (virtual catchments/runoff), #151 (NWM source
priority), #166 (forecast/analysis joining), #9 (validation) and #12 (soil
moisture). This lists dependencies, not current open/closed GitHub status.
