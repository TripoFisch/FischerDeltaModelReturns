# Can the channel retain a sustained weather signal while ignoring a change of sign?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-may-coherence-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Delaying the weather signal using local heat retention gave the smallest mean misses, with remaining day 14 losses.

## Question

A run of cold days may change water temperature more than a single cold forecast between warm days. A warm and cold sequence can also cancel in the heat balance.

## Method

After five days compare two hypotheses with smoothing and the frozen discount. First multiply the current air anomaly by the absolute sum divided by the sum of absolute values over the trailing three days, zero if all are zero. Second apply the station water retention to a causal running air average initialized at day five and update it daily with the new air anomaly weighted by one minus retention. Keep the existing water response after this filter.

## Measured

Use the same full, week two, day 14, tail and 5% site gates against short and seasonal for each region each year. No region-specific selection or retraining. These are separate exploratory mechanisms tested on common outcomes.

## Results

In the two river panels the extra memory gave 0.7794 and 1.5575°C RMSE. Interior errors were 0.6197 and 1.1380°C. Checking three-day agreement in sign gave larger errors of 0.7889 and 1.5731°C in rivers and 0.6289 and 1.1499°C inside.

Both passed against the shorter weather input in all four panels. Both failed against seasonal in 2023. Extra memory missed only the last day requirement there, at 0.8970 and 0.6396°C. The result covers repeated targets within two short weather sequences.

## Physics

A second lag delays the effect of a change in temperature. It can also prolong the effect of one day of air forcing.

## Prediction

The apparent gain in mean accuracy does not remove the adverse last-day comparisons.

## Decision

Check the same equation and alternatives to the day-five anchor on the summer series. Keep both outside operational use.

## Limitations

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Check the same equation and alternatives to the day-five anchor on the summer series. Keep both outside operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-may-coherence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-may-coherence-20261229.json)
