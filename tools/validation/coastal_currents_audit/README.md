# Coastal observation and operator audit

This independent audit accompanies the fixed coastal-current experiment in
`../coastal_currents`. It changes no production model, observation, or threshold.
The dates have already been used in earlier experiments; this is not an independent
forecast-skill assessment.

## What the measurements mean

The [NOAA product metadata](https://coastwatch.pfeg.noaa.gov/erddap/info/ucsdHfrW2/index.html)
describes upper-one-metre surface currents, hourly means on a 2 km grid, with
automated processing quality control. It also exposes DOP components, horizontal
DOP and counts of contributing sites/radials. Our retained adapter fetched only
u/v; finite values alone are not proof of full QARTOD compliance. Its time
attribute references `time_bnds`, but that variable is not exposed in the ERDDAP
variable inventory. An averaging-window midpoint/end convention has not been
established. The primary instantaneous-model/hourly-radar comparison must retain
this temporal-support limitation; no convenient time shift has been applied.

The [NOAA WCOFS implementation report](https://tidesandcurrents.noaa.gov/ofs/publications/CO-OPS_Techrpt_097_WCOFS_2022.pdf)
documents assimilation of related hourly 6 km radar observations over a three-day
analysis window, with a 0.05 m/s assigned error standard deviation. Its historical
description excludes water shallower than 40 m. This is context from the 2022
implementation, not proof that a particular modern shallow observation was
withheld. Its in-situ buoy/tide-gauge comparison is more independent of the
documented assimilation, but measures other state variables.

[QARTOD's HFR manual](https://ioos.github.io/qartod_manuals/latest/HFR/)
explains increasing geometric dilution as increasing uncertainty and cites 10
and the more conservative 1.25 as national-network thresholds in different uses.
The fixed audit uses `hdop < 1.25` and `hdop < 10`, requiring finite nonnegative
HDOP, as two sensitivity screens. These are not a complete QARTOD test suite.

## Actual input checks

The frozen coast and Bay radar NPZ files contain 338 exact hourly timestamps,
2026-11-20 14:00 through 2026-12-04 15:00 UTC, without duplicate, off-hour or
missing timestamps. The coast has 337,225 finite vectors out of 1,425,008 possible
pairs; the Bay subset has 135,176/294,060. The maximum speed is 0.997447 m/s.
The coast status sidecar says 317 retained hours while its NPZ contains 338;
the sidecar is therefore not a whole-cache provenance manifest. The audit hashes
the actual NPZ and keeps that inconsistency visible.

A separate read-only snapshot of the runner's retained native ROMS levels checked
106 files in the scientific window. None of 5,325,440 wet u-face samples,
5,422,960 wet v-face samples or 135,256 wet sea-level samples was missing.
`to_rho` can dilute missing wet-face values because it counts wet masks rather
than finite values in its denominator, but that code risk does not explain these
inspected files. The native top-cell thickness spans 0.265–1.389 m (median
1.216 m); 64.2% exceeds 1 m, none exceeds 2 m. A top-cell value and the published
top-2-metre mean are both approximations to the radar's vertical support.
This mutable runner snapshot is hash-bound separately; it is not claimed to be
the exact pre-transform source of every frozen historical 2D box.

The grid rotation uses the correct east/north trigonometric signs and the ROMS
vertical-interface formulas account for sea level. Two other limitations remain:
finite-level vertical averaging renormalizes missing layers, and missing wet
`zeta` is converted to zero. Neither is activated in the inspected snapshot.
Hourly fields between native three-hour outputs use a cubic spline; those are
retrospective/interpolated diagnostics, not proof of what an issued forecast knew.

The old published radar check used a nearest node within 2 km without checking
triangle containment, and independently removed missing model values per layer.
The new experiment instead uses wet-triangle containment, barycentric sampling
and a common finite mask across all candidate branches/layers. The old nearest
operator remains a same-support diagnostic. Surface comparisons cannot validate
the transported upper-100-metre/full-shallow-depth carrier directly.

## Independent observations available now

The read-only observation-store inventory found no current/velocity time series.
For November 21–December 5 it contains 1,687 SST observations at NDBC 46026,
291 at 46012, none at 46013, and several Bay six-minute water-level records with
3,361 observations. They can check temperature and tidal phase after their own
unit/datum/quality checks; they cannot establish the current candidate's skill.

The [NOAA active current roster](https://tidesandcurrents.noaa.gov/cdata/StationList?filter=active&type=Current+Data)
lists s06010 (Martinez), s08010 (Southampton), s09010 (Oakland Outer Harbor), and
s10010 (Oakland Inner Harbor). The Golden Gate is not listed as active in that
retrieval. New measured-current validation needs actual dated data, instrument
bin depths, deployment/QC metadata and matching model vertical support. No
availability or independent current result is inferred from a station listing.

## Frozen QC reread and reproduction

`plan.json` fixes the window, variables and both geometry thresholds before
candidate outcomes. Fetch only the intersection with the actual primary radar
timestamp range, preserve raw netCDF and metadata, then compare every exact
UTC/location u/v value and finite mask. A failed global parity gate makes the
reread a separate revision sensitivity; it must not silently change the primary
observations. All screens retain candidate-common support and expose losses.

The first copied plan mistakenly typed 06:10 UTC as its freeze time. The tool
clock immediately before launch read 06:04:45 UTC; the local timestamp was
corrected before any acquisition or candidate outcome was inspected. The remote
first-attempt plan and its receipt/hash remain unchanged. Scientific settings
were identical. This is an explicit timestamp correction, not a new declaration.

```sh
python tools/validation/coastal_currents_audit/audit_inputs.py --radar FROZEN_RADAR.npz
python tools/validation/coastal_currents_audit/audit_inputs.py --levels RETAINED_LEVEL_DIRECTORY
python tools/validation/coastal_currents_audit/audit_inputs.py --store OBSERVATION_STORE.sqlite
python tools/validation/coastal_currents_audit/fetch_qc.py --cache FROZEN_RADAR.npz --plan tools/validation/coastal_currents_audit/plan.json --output NEW_DIRECTORY
```

Run receipts live in `evidence/`; the larger raw quality retrieval is retained in
the compute research archive and a lossless gzip copy is included here. Every
individual evidence asset is below the notebook's 8 MB limit.

## Observed outcome

The reread succeeded: all u/v values and finite masks match the primary cache
exactly over 328 hours and the entire 62-by-68 grid. All 327,706 finite vectors
have HDOP below both thresholds (range 0.03–1.24, median 0.77). Both screens
therefore preserve every candidate-common subset and change **no model score**.
The contributing radar count is 2–5. No threshold was added after seeing this
result. `quality-support.json` retains all five declared blocks, all regions,
full-support counts and quality distributions.

The separate independent radar audit passed **42,002 scalar checks across 3,312
scored branch panels**, including both spatial operators, all three temporal
sensitivities, source-overlap comparisons, pooled/per-cell correlations and
declared held-block gates. It also reconstructed coast/Bay samples and common
masks from the source series. Maximum arithmetic discrepancy was 5.68e-14.
The first audit attempt retained float32 arithmetic for some nearest-node
components while the scorer explicitly used complex128; that audit-only
precision discrepancy was corrected by explicit float64 inputs, keeping the
1e-10 comparison tolerance. No model or metric definition changed.

Across the primary coastal surface panel, E1 vector RMSE improves only from
0.246376 to 0.245937 m/s; zero current scores 0.228959 m/s. On the separate
matched repeat-baseline panel, E1 scores 0.231681, zero current 0.216600 and the
observed 24-hour repeat 0.209277 m/s. All three temporal conventions retain the
same ordering of E1 versus control and zero current. The held coastal near-Gate
panels have no support. The result supports a small diagnostic improvement after
the flux-consistency change; it does not establish an independent skill gain
over simple baselines, validate inlet currents, or establish 14-day forecasts.

```sh
python tools/validation/coastal_currents_audit/check_quality.py --qc tools/validation/coastal_currents_audit/evidence/radar-quality.npz --model-plan tools/validation/coastal_currents/plan.json --output quality-support.json
python tools/validation/coastal_currents_audit/audit_scores.py --scores RADAR_H2_DIRECTORY --plan tools/validation/coastal_currents/plan.json --fields FIELDS_H2_DIRECTORY/series.npz --output radar-independent-audit.json
```

The quality acquisition used 0.700 CPU seconds and a journal-reported 240 MiB
peak, mostly waiting for NOAA. The successful complete score audit used 10.302
CPU seconds, 992 MiB peak and zero swap. Resource limits and the earlier failed
audit are recorded in `evidence/execution.json`. No production correction is
promoted by this independent audit alone.
