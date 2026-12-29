# Is the day-five anchor alone carrying the apparent gain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-anchor-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A single day of weather carried some of the signal but did not explain the full gain.

## Question

With a slow response the extra filter may translate one anomalous day into prolonged warming or cooling. Preceding air is available in the same vintage.

## Method

Evaluate three controls beyond day five. Hold the day-five departure fixed. Alternatively relax it toward the seasonal normal using the fixed 2021 and 2022 air correlation once a day. Finally start the filter at the average of days three through five and apply the same station-specific heat memory used in the first test. All other inputs are identical.

## Measured

Report the same whole and week two, final day, upper tail and site protections for each, against short, seasonal and smooth. Report which dominates the single-day anchor on average within each group. Do not combine successes across locations.

## Results

In all six groups the original extra delay gave lower full RMSE than holding the day-five departure, fading that single signal or starting from three days of air. In 2024 river error was close at 0.96767°C with memory and 0.96773°C with the constant departure.

The constant departure passed against all three references in just two groups. Fading and the three-day anchor passed none against all three, though both improved on seasonal in at least five groups.

## Physics

The retained state of a single earlier forecast day is useful on some sequences. Combining later air with that state still added information.

## Prediction

None of the alternatives resolved the short and long lead conflicts across areas and years.

## Decision

Keep the different starting assumptions as diagnostic controls only.

## Limitations

Use Sturgeon 2.1.3 and the frozen 12 station temperatures, air history, short and extended inputs. Starts at 08 UTC daily July 1 through November 19 of 2023, 2024 and 2026, scored through day 14. Available water history by measurement time only, at least 18 paired hours a day. Reused development dates. No new decisions on the public model. Keep protected dates closed. Day counts and forecast tests share observations.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the different starting assumptions as diagnostic controls only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-anchor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-buffer-anchor-20261229.json)
