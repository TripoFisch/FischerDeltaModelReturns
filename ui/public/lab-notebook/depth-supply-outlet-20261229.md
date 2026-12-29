# Did a pulse of river water explain the salt excess at Port Chicago?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-outlet-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The river-flow estimate fell before November 19. The large excess appeared mainly during the saltier half of the simulated tide.

## Question

When the November correction persisted too long, was extra freshwater already flowing past the four Delta gauges at launch? Did the nearest stations freshen in sequence or change together?

## Method

Use the published USGS four-channel construction at Rio Vista, Threemile, Jersey Point and Dutch Slough. Keep signs as recorded. Verify source hashes, locations, units and timestamps. Reject conflicting duplicate samples. Count provisional, approved and qualified readings separately. Compare the broad unflagged series including provisional with approved-only data. Document revision clocks instead of assuming a completed archive was available in real time.

Using measurements only through each cutoff, estimate residual outflow over two adjacent 72-hour windows by fitting daily and twice-daily astronomical tides, with a constant. Require at least 80% valid clocks in each channel and full rank. Compare the signs to the strict 24, 24 and 25 hour running averages wherever every reading is present. Record the 36.125-hour lag. Audit omissions at the four sites. Use the original and strictly earlier quarter hour, six-hour and full-day data cutoffs.

Separately inspect later flows as a diagnostic only. Compare consecutive 72-hour means and 25-hour station means, the uncorrected and retained errors, coverage and direction at Port Chicago, Mallard, Grizzly Bay, Collinsville and Antioch. Include latest-cycle scale, rolling water volume, high and low salt changes. No diagnostic can supply a prediction.

## Measured

Look for a robust freshwater increase before the excess and a consistent subsequent response from inland to seaward sites. Compare the November event with all five others. Disagreeing flow signs, later forcing or missing coverage cannot establish the proposed cause.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

Across the four gauges, the adjacent three-day estimates fell from 675 to 445 m³/s. Removing the launch sample still gave a decline of 216. Stopping six hours earlier gave a decline of 160. Ending a whole day earlier instead gave a small rise of 8. The first three later 72-hour periods averaged 457, 421 and 403. The fourth had insufficient coverage.

On November 19, Port Chicago averaged 19,260 µS/cm in its last measured 25 hours. The next six supported cycle means were 18,419, 16,352, 15,799, 15,874, 15,745 and 16,491. Grizzly Bay also eased from 19,106 to 15,992 before launch. Collinsville and Antioch both saw an earlier fall interrupted by a partial last-cycle recovery.

Grouping by the simulated concentration within each cycle, the prior estimate averaged 3,438 too high on the saltier half at Port Chicago, against 1,329 too high on the fresher half. The raw calculation averaged just 203 too high on the salty half. All four flow records were provisional. We excluded 192 estimated Dutch Slough readings and found no conflicting duplicate.

## Physics

The interrupted fall at several locations is consistent with an earlier change in water supply. A new surge of freshwater at the four gauges was absent at launch. Estuary storage and differences in station position prevent attributing the error solely to river discharge.

## Prediction

Measurements from later blocks were used only to explain previous errors. Archive revisions include changes after the nominal launch and the discharge test lacks an approved-only estimate.

## Decision

Reject the claim of a rising pulse at launch. Keep earlier freshwater delivery and changing marine supply as separate hypotheses.

## Limitations

Residual channel flow includes storage, wind and measurement error. A changing salinity at fixed sites does not identify a water parcel or prove the fate of the local salt.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the claim of a rising pulse at launch. Keep earlier freshwater delivery and changing marine supply as separate hypotheses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-outlet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-outlet-20261229.json)
