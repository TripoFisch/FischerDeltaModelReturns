# Does extra thermal delay make the temperature warnings more reliable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-excursions-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Extra delay reduced some false alarms and increased missed excursions.

## Question

Spring showed that a better mean forecast could still produce a false crossing.

## Method

On the same forecast clock compare the single-day and three-day anchors, seasonal, short and smooth. Score daily mean temperatures on all 24 forecast hours against observed means supported by 18 or more hours at 9 to 24 and 11.9 to 21.9°C inclusive. Tally false and missed excursions in each group. Repeat excluding observation means within 0.5°C of a boundary.

## Measured

No larger count of misses or false excursions versus smooth, short and seasonal on all supported unfiltered panels with confirmed excursions. Retain the total scores, including event-free groups. No changes to biological behavior or notices.

## Results

Across two ranges and 66,672 forecast station-days, smoothing gave 4,445 missed and 5,168 false excursions. Extra memory gave 4,472 and 5,140. Its three-day starting variant gave 4,466 and 5,161.

Only two of twelve comparisons protected both error counts against every reference with extra memory and three with the alternative starting value. Outside the half-degree boundary the same numbers passed. Every primary group contained excursions.

## Physics

Temperature range decisions depend on the timing and direction of individual crossings. Overlapping starts and shared events contribute repeatedly.

## Prediction

Neither delayed calculation meets the registered excursion requirement.

## Decision

Preserve the existing behavior. Do not interpret a lower count of false alarms as a general improvement.

## Limitations

Use Sturgeon 2.1.3 and the frozen 12 station temperatures, air history, short and extended inputs. Starts at 08 UTC daily July 1 through November 19 of 2023, 2024 and 2026, scored through day 14. Available water history by measurement time only, at least 18 paired hours a day. Reused development dates. No new decisions on the public model. Keep protected dates closed. Day counts and forecast tests share observations.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Preserve the existing behavior. Do not interpret a lower count of false alarms as a general improvement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-buffer-excursions-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-buffer-excursions-20261229.json)
