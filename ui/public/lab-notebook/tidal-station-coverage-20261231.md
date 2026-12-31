# Can the public scorecard include the actual tidal gauges in four more regions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-station-coverage-20261231.html) · Forecast verification · 2026-12-31 · completed

Thirty-eight gauges in four regions now have a testable forecast at their own cross section. The difference from a channel average reached 43 cm RMS. These new station comparisons begin with the first confirmed public delivery.

## Question

What portion of the station network can be checked using the water level the solver computes at the gauge itself?

## Method

Start with every declared water-level station in these four tidal model files. Fix the assignment by the existing open-network section locator, never by observed score. Require one mapped channel, an observed water-level feed and a known common vertical datum. NOAA stations use metres relative to NAVD88 and must have the NAVD observation qualifier. Rijkswaterstaat uses metres above NAP after the existing ingestion filter. Report missing stations. Keep boundaries and other potential input sites separate from sites declared held out. Verify that no designated independent location is a stage input. Use water level from the hydraulic simulation only. Do not substitute a separate tide service or a fitted short-range forecast.

Using the same frozen boundary inputs as tidal-window-integration, store the output at that cross section and compare it to the currently archived channel-mean alternative on the exact same clock. For a coverage check retain only 15-minute times strictly after a simulated publication, up to 14 days afterward. Compare counts, continuity, nonfinite values, location identity and timestamp integrity. Quantify the disagreement in cm. The two estimates are not measurements. Do not backfill earlier publications using a newly rerun field. Require a linked, time-stamped forecast file, an exact matching source and section, and a later observation in the same units. Require a missing file or a stale or corrupted receipt to leave the affected forecast unscored.

Test one future and one earlier observation, a shifted datum, late delivery and a duplicate timestamp. Keep previously configured tidal gauges and river scores intact. Show new gauges as awaiting measurements until true forecasts mature. Reject any change to simulated trajectories or past scores. Check regional coverage, archive handling and score aggregation on all nine models before adoption.

## Measured

Number of measured stations with both a modeled section and an identified feed by region.

Paired time samples, endpoints and RMS difference between the actual station and the spatial channel mean in centimetres.

## Results

We located 29 Rhine–Meuse, four Columbia, three Puget Sound and two New York gauges. Twenty-four are designated independent. The other 14 have no such designation. None was a stage boundary. One Puget Sound site (9446807) has no matching level feed. The first pass detected Marollegat twice. We kept one record after confirming the same station, section, channel and datum.

A simulated delivery 3,667 seconds after the model origin left exactly 1,344 quarter-hour times per station over the next 14 days, 51,072 in total. All 3,385,510 prior field values in the control comparison stayed unchanged.

The largest station-to-channel RMS differences in each region were 43.04 cm at Marollegat, 16.84 cm at Skamokawa, 7.05 cm at Bremerton and 3.36 cm at The Battery. The largest single difference at Marollegat was 76.25 cm.

The scratch archive initially used a different filesystem and could not link the files. On the same volume the actual archive path accepted each simulated receipt once, rejected an unconfirmed sighting and recovered the planted 12.5 cm difference at all 38 stations. The 33 targeted tidal tests passed. The frozen all-region check added only configured stations, with no change to prior errors or matched counts.

## Physics

A tidal signal varies along a channel. A correct water level at the instrument can therefore disagree substantially with an average over the whole channel. The difference by itself cannot identify which value is closer to a reading.

## Prediction

No claim of improved forecast accuracy. Compare original station files against later observations only, keeping unconfirmed stations separate from the held-out set.

## Decision

Retain section-level forecasts and receipt checks for prospective scoring. Never reconstruct older station forecasts from reach averages. Keep hydraulic parameters unchanged.

## Limitations

Channel mean differences are an observation-location diagnostic only.

Present-day agreement with a gauge cannot establish past operational skill. A declared holdout is not proof against all indirect upstream influence.

## Reproduction

Run map_stations.py from the repository root with the project Python environment. Use the four frozen field replays described in tidal-window-integration and enable the supplied tidal_scores.toml files. Pass their parent folder and a new output filename to report.py. Run check_archive.py with the same parent folder to exercise temporary stores and synthetic measurements.

Run pytest on python/tests/test*tidal*.py. For the historical guard, compare the same read-only 00 UTC December 31 score archive with the original and expanded station configurations. A new location must add no historical pairs.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Closed the geometry, registration and clock audit. Real station accuracy awaits delivered forecasts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-station-coverage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-station-coverage-20261231.json)
