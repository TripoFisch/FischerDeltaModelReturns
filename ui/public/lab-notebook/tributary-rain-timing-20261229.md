# Does a better daily mean still miss the peak?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-timing-20261229.html) · Weather and runoff · 2026-12-29 · completed

Different calendar labels identify the same flood peak. No correction to the gauge clock was justified.

## Question

Which late-November leads identify the dangerous fast rise, and when are the errors larger than reasonable observation ambiguity?

## Method

Compare daily and exact-clock peak timing, integrated storm volume and peak size at Cow, Cottonwood, Battle, Bend using the prior thermal-source 14 November–1 December USGS extract, where supported. Identify flow rises before and after forecast source modification. Repeat daily statistics ignoring estimated targets and under a 5% flow perturbation and test all forecasts against deliberately corrupted post-issue observations.

## Measured

No skipping large misses, no temporal resynchronization on evaluation. Keep all overlapping issue counts explicit. Treat a 5% uncertainty as a scenario, never a manufacturer guarantee. Forecasts must be unchanged if all future gauge data are removed. Preserve native clock and revised-observation caveats.

## Results

USGS labels the 1,396 m³/s daily peak at Bend as November 22. The earlier average ends November 23 at 08 UTC. USGS on-hour means under the two endpoints were 1,399 and 1,390. The measured instantaneous crest reached about 1,594 at 19 UTC on November 22.

The November 18 HEFS mean forecast peaked ten hours late at 788. The actual crest was 83 hours after the replay launch. All 504 point and interval checks across the two eight-issue panels survived removal of the launch-day and later daily observations.

## Physics

Clock and sampling conventions cause small differences in daily averages. They cannot explain this missed crest. A shorter issue may verify only the recession.

## Prediction

All 448 matched daily observations in each main panel were unflagged and a 5% measurement stress did not reverse the winter model loss.

## Decision

Keep both raw clocks and explicit window labels. Do not resynchronize the records to improve forecast timing.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-timing-20261229.json)
