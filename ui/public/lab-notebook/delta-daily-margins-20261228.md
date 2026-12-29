# How far do the forecast errors and competitor gaps extend through day fourteen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-daily-margins-20261228.html) · Delta salinity · 2026-12-28 · completed

The apparent winner depends on the reference and the location.

## Question

The frequency of wins can disagree with the average size of a miss. Do matched wins turn on just one sensor value?

## Method

Use the prior control, the final qualified research choice if any, and its component calculations separately. On 43 sites and six dates show each day with at least 24 common readings, error relative to measurements, size of wins and losses versus holding the issue reading, and paired coverage. Separate full days from the shortened last day of November 19. Compare three matched historical DSM2 QUAL runs, full and first five days plus daily, on the five best-matched sites and the seven nominal ones. Keep Emmaton out. Recheck full and first five win direction under hypothetical 3% truth shifts and loss of the most influential paired reading.

## Measured

Reproduce archived full-window counts, clocks and nominal paired errors. Report masks and any unstable or reversed wins, no aggregate combining incompatible support. This is an accounting check only and cannot be used for selection or an operational forecast claim.

## Results

The guarded run beat a held reading in 96 of 231 station-starts. Mean RMSE was 436.12 versus 601.71 µS/cm. The typical win was 144.30 µS/cm and the typical loss was 46.81 µS/cm. The point estimate with surviving water won 97 with mean RMSE 434.74.

Both won 10 of 15 comparisons at five matched DSM2 QUAL sites with mean RMSE 607.94 against 616.17 µS/cm. Typical wins and losses were 12.36 and 5.00 µS/cm. Using seven nominal locations gave 14 of 21 and errors of 853.08 versus 859.41. Through five days these errors were 851.02 versus 860.91.

## Physics

All rows compare the same quarter-hour measurements. The two extra sites have less certain spatial matches. The last event covers 332 hours.

## Prediction

The direction of the average advantage conceals many small losses and the comparison is retrospective.

## Decision

Keep daily scores, bias, station counts and both location definitions together.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep daily scores, bias, station counts and both location definitions together.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-daily-margins-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-daily-margins-20261228.json)
