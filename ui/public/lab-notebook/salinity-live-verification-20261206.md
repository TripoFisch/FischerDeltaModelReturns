# Verifying the first elapsed salinity forecast targets

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-live-verification-20261206.html) · Delta salinity · 2026-12-06 · running

The frozen forecasts now have seven accepted observations at four sites, covering only 15–30 minutes of lead. Initialization improves three western pairs but worsens the interior and aggregate; the 25-hour mean wins overall on the supplemental baseline support. Verification remains preliminary.

## Question

As observations arrive, do the unchanged pre-origin forecasts beat their separately frozen simple baselines on exactly the same station-time supports?

## Method

Check the s5 forecast, both baseline versions, receipts and scoring code against fixed hashes before and after each capture; never rerun or reinitialize the model.

Request only elapsed CDEC timestamps, retain actual HTTP receipt time, raw flags and source dates, and keep every hourly observation vintage and QA decision immutable.

Score all six predictors on one exact common mask per named baseline version, with western, interior, station, lead and daily panels and every harm.

## Measured

CDEC response received at 03:57:09 UTC for a 03:45 UTC cutoff: three elapsed target times, 24 possible station-times and seven accepted observations.

Original store baseline support: two ANH pairs. Supplemental pre-origin primary baseline support: OBI two, CSE two, EMM one and ANH two pairs, all at 03:15–03:30 UTC.

## Results

Supplemental aggregate MAE (µS/cm): free 368.288, once initialized 372.054, native boundary 368.288, persistence 405.571, 24-hour repeat 303.429 and 25-hour mean 227.758.

Western three-pair initialization MAE improves 726.701 to 642.595, while the 25-hour mean is 217.375. Interior four-pair initialization MAE worsens 99.479 to 169.148.

Original two-pair ANH MAE: free/native 166.977, once initialized 292.257, persistence 677.500, repeat 422.000 and mean 310.093. This mask differs from the supplemental comparison.

All 63 original and 204 supplemental overlapping panel harm records are retained. No complete daily mean qualifies; 1,265 quarter-hour target times remain unelapsed.

Independent raw-row and scalar audit passes 31,815 checks; eleven focused tests pass. The frozen prediction and baseline hashes are unchanged.

## Physics

The physical branches and station operators are unchanged. These observations test prediction errors only; this capture adds no new salt-budget closure measurement.

## Prediction

The initial seven-pair sample is too small to establish forecast skill. The native and free predictions coincide on the verified prefix; initialization has both improvements and harms.

## Decision

Continue versioned elapsed verification without tuning or promotion. The finite hourly compute job must be installed from merged main using runner/compute/install_salinity_verification.py; actual activation is recorded separately on compute.

## Limitations

Only four sites and 15–30 minutes of lead are verified. MDM, PPT, PCT and JER have no common support; daily and later-lead results remain pending.

Provider flags and revisions may change; each observation vintage remains separate rather than silently replacing earlier scores.

No prospective storm classification was frozen, so no storm subset is selected from these outcomes.

The frozen horizon ends December 19 at 08:00 UTC, 19 hours short of 14 days. Missing forecast support is not extrapolated.

## Reproduction

Run the package's read-only independent audit against the retained capture and immutable prior forecast evidence.

Future captures are bounded, locked and resumable; same-hour successful repeats validate hashes and do no network work. All prior completed and interrupted attempts enforce a single code/QA identity across hours before any request; the reviewed deployment proposal uses a fresh v2 root and preserves the initial executed source and capture.

The repository installer verifies main ancestry, exact source bytes and the shared compute caps, and requires a successful first capture before enabling the finite timer. The initial capture and its executed source remain unchanged in a separate evidence chain.

## Record history

- 2026-12-06 · First elapsed primary-provider observation vintage scored against unchanged s5 forecasts and both separately named pre-origin baseline captures. Existing prospective evidence remains immutable.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-live-verification-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-live-verification-20261206.json)
