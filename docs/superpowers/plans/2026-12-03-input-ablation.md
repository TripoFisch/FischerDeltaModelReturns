# Rain and additional input ablation implementation plan

This is the Task 6 addendum to the [model-quality plan](2026-12-03-model-quality.md).
Implementation follows the same subagent and test-driven development workflow.

## Goal

Measure the effect of hourly NOAA MRMS Multi-Sensor QPE Pass 2 on the existing
curve-number contribution for a configured Bay-Delta catchment. Record the
availability and evidentiary limits of the existing satellite and land feeds.

## Architecture

Collecting MRMS is an opt-in validation action. Keep each compressed GRIB2
file with its source URL, digest, archive modification time, and collection
time. Decode only the native Pass 2 parameter and align each observation
with its hour ending at the product validity timestamp. The GRIB message
describes it with an instant template, so the NOAA product definition
supplies the accumulation duration. Use the project's HTTP client and area
selection function. Use ecCodes only in the experiment environment.

Use the same catchment and existing runoff functions for these three
forcing variants.

1. Stage IV daily totals distributed evenly across their native noon-to-noon
   windows.
2. MRMS hourly totals distributed evenly within those same daily windows.
3. MRMS native hourly totals.

The middle variant isolates temporal resolution within one product. Use
Stage IV for the antecedent spin-up in all three runs, keep catchment and
runoff parameters fixed, and match scoring support and the gauge baseline.
Keep the forcing comparison separate from the operational NWM or RFC
inflow. The experiment never adds these independent rainfall estimates
to already rainfall-driven flows.

## Files and interfaces

- Create `python/fdmr_adapters/mrms.py` with bounded grid selection, spatial
  coverage and no-coverage counts, immutable cached hourly payloads, and
  an availability cutoff. Values are millimetres for the native hour.
- Create `python/tests/test_mrms.py` for a recorded-format grid, negative and
  zero cells, mismatched hour/product, and archive availability metadata.
- Create `tools/validation/virtual_gauges/rain_ablation.py` as an explicit
  read-only experiment over configured catchment, UTC date range, archived
  radar and gauge data, writing a machine-readable local report.
- Create `python/tests/test_rain_ablation.py` for common support, forcing
  conservation, incomplete input refusal, and fixed observation baseline.
- Document the runner command, evidence and promotion decision in
  `docs/quality/rain-input-ablation.md`.

## Verification

- [ ] Exercise the archive metadata and coverage regressions before and
  after implementing the adapter. Confirm a known November 30 archive
  file's real product code, timing, and counts against independently decoded
  data.
- [ ] Exercise paired scoring and preservation of daily precipitation depth
  before and after adding the experiment. Use Stage IV, MRMS and actual
  USGS 11329500 records in runner scratch. Score only hours with enough USGS
  samples in the same precipitation and discharge support. For peak or
  volume statistics, show the paired-hour coverage explicitly.
- [ ] Use archived metadata to report nominal source latency, archived
  modification lags, and the limit on replaying late revisions. Recorded
  retrospective precipitation cannot stand in for an issued weather forecast.
- [ ] Inspect fresh and historical samples from the existing SMAP, SNODAS,
  OPERA and ECOSTRESS paths. Report whether the observations can support a
  future event test and record the previous held-out SMAP result. Keep
  these feeds separate from river inflow and the rainfall ablation.
- [ ] Run the focused tests, check the raw experiment results and document
  any evidence of benefit, harm, or unresolved performance before review.

## Review focus

- Recorded availability must govern any cutoff. Unknown archive timestamps
  never establish historical availability.
- Negative and missing grid codes are excluded, while zero is measured
  coverage. A wrong product or hour is surfaced.
- Baseline and candidate flows use identical observation hours and gauge
  base flow. An uncovered model interval never becomes a dry measurement.
- The report distinguishes short retrospective runoff behavior from
  prospective forecast skill, and the experiment remains opt-in.
