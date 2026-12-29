# Can we test the temperature forecast on earlier years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-older-temperature-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The historical comparison now includes two additional partial seasons.

## Question

The 2026 gain is largely one disagreement at Freeport. Are two earlier seasonal records sufficient for an independent comparison?

## Method

Download only public measurement series for CDEC sensor 25 using the 12 existing event or hourly definitions. Use a half-year lookback, preserve source receipt uncertainty, screen only units and physically implausible values using the adapter bounds. Log gap coverage, conflicts, units and checksums. Use the original solar method, holds and weekly controls. Keep 2025 targets closed until candidate code is frozen and independently checked.

## Measured

Require at least four stations in each group, at least 75% of the possible station-days in each reporting group for each year and at least 90 starts per participating site. Report shortfalls. Never imply live arrival support or extrapolate an earlier gain to a year without support.

## Results

In 2024 there were 11,367 usable river days and 11,104 interior days. In 2025 there were 9,747 and 9,062. Each year offered 142 possible starts at 12 locations.

Each group included six sites. Even the lowest total of 9,062 overlapping station and lead days was 76.0% of 11,928. The minimum was 108 starts at any site in 2025 and 124 in 2024.

## Physics

Hourly measurement support can be reconstructed. Original receipt clocks remain unavailable.

## Prediction

Older measurement series support a temporal transfer test.

## Decision

Retain the historical archive separately from issued scores.

## Limitations

Dedicated historical test on the public CDEC series for 12 Bay-Delta stations, not the existing reserved experiments. Calibrate no parameters against 2025. Use 2024 for exploratory tests and 2025 once as temporal transfer. Only as-of measurement dates are supported. Receipt times are unavailable. For each of the two years use 142 starts at 08 UTC July 1 to November 19 and 336 hours of verification through December 3. Require exactly the same valid times and at least 18 paired hours per day. Keep raw gaps, warnings and station counts. Use no centered reading filter on forecast inputs. Public forecasts, production and protected reserves are unchanged.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the historical archive separately from issued scores.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-older-temperature-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-older-temperature-20261228.json)
