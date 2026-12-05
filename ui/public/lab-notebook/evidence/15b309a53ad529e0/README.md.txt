# GEFS rainfall archive and reconstructed November experiment

**The archive works; raw GEFS rainfall through the present curve-number runoff
model failed the quality gate. Keep it as an archived research/shadow input.**
Coverage through day 14 is an engineering improvement, not demonstrated forecast
skill. Production use remains separately controlled and disabled by default.

The collector retains one NOAA issue, control plus 30 perturbations, all 64
six-hour precipitation intervals through 384 h, the original indexed GRIB messages,
and their hashes/receipt times. Only complete ensembles qualify. A runner receives
the compact manifest and catchment arrays; its first import time also constrains
eligibility. Missing/corrupt records never become zero rainfall. If the newest
local archive is corrupt, selection can fall back to an older eligible issue and
retains the error receipt. A killed collector releases its OS lock automatically.

## What was tested

The fixed [original plan](plan.json) was recorded before scores: GEFS issue
**2026-11-17 00:00 UTC**, forecast origin **08:00 UTC**, 336 h evaluation, five
existing catchment definitions, and 240 h antecedent rainfall. All 1,984 forecast
source Last-Modified timestamps were before origin (03:47:13–06:39:27 UTC).
The files were nevertheless captured on December4, so this is **a reconstructed
forecast diagnostic, not proof of an operational forecast held on November17**.

The weather ablation compares the full GEFS ensemble against the **same GEFS
first seven days followed by explicitly missing weather substituted with zero**.
It isolates the effect of completing week 2; it does not reconstruct an unavailable
historical NWS forecast archive. NOAA StageIV daily catchment precipitation is
the rainfall verification source. The flow comparison uses USGS 11329500 at Dry
Creek, four distinct unflagged quarter-hour values per hour, all cases on the same
supported hours. Observations remain provisional. Persistence is the median of
the last 24 supported pre-origin hourly values within 72 h (0m³/s in this case).

Runoff is unchanged: CN 77,842.9km²,7.9h lag,24h dry-event reset, and the production
unit hydrograph. Each weather member is routed separately before averaging flow.
An observed-future-rain oracle passes the same observations through that fixed
physics; it is explicitly not a forecast. Generated runoff and the entire routed
tail conserve volume for every member.

### Initialization caveat and separately declared sensitivity

Independent review found that the original daily-rain initialization was partly
retrospective: the bucket ending November17 at12:00 contained four post-origin
hours. Uniform allocation assigned 9.492 mm from that incomplete day to the final 20
antecedent hours. The original plan and [results](retrospective-results.json)
are retained unchanged and must not be described as causal initialization.

The [separate sensitivity plan](antecedent-plan.json), declared before its scores,
replaces those 20 h with **5.637 mm of ensemble-mean precipitation from GEFS
November16 12:00**. All 124 records in this24h antecedent forecast have source
Last-Modified times November16 15:48:26–16:00:03, before origin. Every future
weather member and the oracle share this same estimated antecedent rain. This
avoids pairing member identities across different issues as if they formed a
coherent joint ensemble. No initialization observation bucket extends beyond
origin in this sensitivity. Contemporary capture/revision uncertainty remains.

## Results

With the corrected antecedent sensitivity, Dry Creek flow errors are:

| Fixed case | Full 14 d RMSE,m³/s (285/336 h) | Week 2 RMSE,m³/s (164/168 h) |
|---|---:|---:|
| Full GEFS weather |16.619|20.586|
| Same GEFS week 1, then missing-as-zero |5.687|0.117|
| Observed-future-rain oracle |30.816|0.127|
| Pre-origin flow persistence |0.818|0.124|

The original retrospective initialization gave16.918,6.510,31.880 and0.818m³/s
respectively over the full window. Removing the specific initialization leak
does not reverse the result. The forecast end cuts off some routed water; complete
tail budgets are reported separately from evaluation volumes. Missing gauge
hours censor whole-window peak and recession claims. All quoted verification
volumes are covered-hour volumes, not complete storm totals.

GEFS week 2 mean precipitation was too wet in all five catchments:

| Catchment | StageIV week 2,mm | GEFS week 2 mean,mm | Native daily rainfall RMSE: full / zero-tail,mm |
|---|---:|---:|---:|
| Dry Creek–Mokelumne |16.79|48.85|7.41 / 5.93|
| Calaveras–Stockton |5.18|32.63|5.44 / 4.41|
| Laguna Creek |9.67|48.85|7.01 / 5.22|
| Badger Creek |8.25|43.69|6.09 / 4.66|
| Dry Creek–Putah |24.17|55.00|5.72 / 5.27|

Daily RMSE uses 13 native 24 h StageIV intervals wholly inside the evaluation
window; period totals allocate partial edge days uniformly. Full 14 d rain-total
CRPS improves in two catchments, but daily rainfall RMSE worsens in all five and
daily CRPS worsens in four. Total-volume cancellation must not be mistaken for
storm-timing skill. The five areas are correlated; each selects a single0.5°
GEFS cell, and Dry Creek–Mokelumne and Laguna select the same cell.

Week 2 full-GEFS flow has about 85.4% coverage in its nominal central 80% member
range, but the mean range width is37.37m³/s against an observed covered peak of
about0.375m³/s. That is not evidence of a useful calibrated probabilistic
forecast. Its covered mean runoff volume is8.754million m³ versus0.0507million m³
observed. The total-precipitation product includes snow as liquid equivalent;
this lowland experiment assumes it is immediately liquid, not a snow model.

The fixed runoff physics also fails with observed future rain over the full
window. Improving weather alone therefore cannot solve the flow error. Next
work should test independently parameterized continuous soil/loss storage and
channel transmission losses, then verify event budgets and recession across
independent wet/dry conditions. Weather calibration needs multiple untouched
origins, climatology and persistence baselines, precipitation bias/timing scores,
CRPS and reliability, followed by member-wise runoff verification. Do not tune
those choices to this one origin or treat the zero-tail diagnostic as a strong
forecast competitor.

## Reproduction and provenance

[receipt.json](receipt.json) hashes the frozen plans, compact inputs, both results,
and trajectories. [inputs/observations.json](inputs/observations.json) retains
all 25 StageIV daily source URLs/hashes, five-area cell counts, and the original
USGS records/qualifiers; Nov 7/8 initialization grids were retrieved from the
official NOAA source into a new scratch directory. The two forecast manifests
retain every NOAA index/message hash, member, interval, URL, issue, source
Last-Modified and first capture time. Full raw messages remain under
`/srv/fdmr-compute/gefs/archive` on the Bay compute server. No private account
tokens or authentication headers are included. The original independent review
reproduced all eight flow case/window score sets and 20 rainfall-total comparisons.

From the repository root, with the Python package installed:

```sh
python tools/validation/gefs_weather/run.py \
  --cycle tools/validation/gefs_weather/inputs/forecast \
  --data tools/validation/gefs_weather/inputs/observations.json \
  --plan tools/validation/gefs_weather/plan.json --output /tmp/gefs-retrospective

python tools/validation/gefs_weather/run.py \
  --cycle tools/validation/gefs_weather/inputs/forecast \
  --data tools/validation/gefs_weather/inputs/observations.json \
  --plan tools/validation/gefs_weather/plan.json \
  --antecedent-cycle tools/validation/gefs_weather/inputs/antecedent \
  --antecedent-plan tools/validation/gefs_weather/antecedent-plan.json \
  --output /tmp/gefs-antecedent
```

Output directories must be new. Reproduction code hashes can differ from the
original snapshot after validation-only improvements; numeric results remain
reproducible from the frozen inputs. Neither command downloads data or requires
ecCodes/native solver bindings. Collection itself requires optional ecCodes.

Primary product documentation: [NOAA GEFS inventory](https://www.nco.ncep.noaa.gov/pmb/products/gens/),
[NOAA APCP accumulation and units](https://www.nco.ncep.noaa.gov/pmb/products/gens/gec00.t12z.pgrb2af06.shtml),
[NOAA public GEFS archive](https://registry.opendata.aws/noaa-gefs/).
Every StageIV daily URL is retained in the observation input; for example,
[November17 StageIV native grid](https://water.noaa.gov/resources/downloads/precip/stageIV/2026/11/17/nws_precip_1day_20261117_conus.nc).
