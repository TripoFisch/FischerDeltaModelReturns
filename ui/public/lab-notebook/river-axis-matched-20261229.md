# Does a closer station projection help on the same survey paths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-matched-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Wheatland improves at the same 61 survey offsets, but the alternate projection fails at another gauge.

## Question

At Wheatland 61 survey rows can be drawn from the registered chainage and 71 from a projection. Does the apparent gain survive when the exact same offsets and neighborhood distances are compared?

## Method

Use all seven gauge positions where the previous two-date study has a local model axis. Keep one row per original signed survey identity and identical positions relative to each origin every 10 m out to 400 m. Report matched counts, full support and loss at each stage. Contrast registered origin, exact nearest-segment projection and a conservative projection used only when more than 100 m of along-river displacement has less than 100 m of transverse miss. Give each gauge equal influence. Separately exclude extrapolated positions for both methods.

## Measured

Require improved 5, 15 and 30 m proximity on common positions in both years and all three thresholds. No individual gauge may lose more than 5 percentage points at 15 m. Preserve all exclusions and the difference between transverse and along-axis error.

## Results

The closest projection improves Wheatland proximity within 15 m from 0 to 59 of 61 in both image years. Newman above the Merced falls from 51 to 44 of 52 in 2020. A displacement gate does not prevent that loss.

Among 366 matched survey rows at six stations, equal-station proximity rises from 80.67% to 95.14% in 2020 and 64.50% to 87.50% in 2022. Restricting the comparison to 302 rows inside both drawn axes still improves average proximity.

## Physics

Moving a station changes which river section is represented. A marker can be on a bank, and the nearest vertex can be a poor origin.

## Prediction

The average improves, but the 2020 local loss exceeds five percentage points. No predictive or hydraulic benefit was established.

## Decision

Reject unguarded marker projection as a global repair. Continue independent checks at Wheatland.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-matched-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-matched-20261229.json)
