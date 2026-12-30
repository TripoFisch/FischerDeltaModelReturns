# Can empty forecast histories be filled from issued, matched tidal observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-score-coverage-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The daily forecast calendar missed a separate tidal archive. Seven of eight gauges supplied 1,628 next-day matches for 27–29 December 2026. Istanbul had no readings. Its last listed report was 4 December.

## Question

Can the displayed history use genuine issued matches without inventing scores for missing readings or treating a boundary as independent?

## Method

Start from 2.1.4 at 1194c3aae756e811de8766539a78a645bff24d0e. Inspect the existing forecast ledger, tidal archive and public gauge sources. Compare unmodified reporting with an explicit separate tidal history, retaining the published clock, actual publication and target time. Check independent, regional and boundary stations separately.

Trace the missing Istanbul reading from source to score. Use gauge metadata, an alternate supported upstream observation route or aligned within-source differences only where defensible. Never infer observations from the forecast. Reject altered issue times, duplicated pairs, future readings, reconstructed issues presented as live, or any change to ordinary scores.

For each observation time, keep the latest eligible publication from each UTC issue day, with a forecast lead of at most 48 hours. Both forecast and observation must exist at both endpoints of an hourly change. Require both targets to follow publication and the model clock. Exclude issues without verifiable publication. Do not add overlapping lead bands.

For the four public 2.1.4 report pairs use only next-day daily summaries. Each has one identified issue date and one completed target date. Assemble each offline calendar at the later of the two report times. Save both original times. Require identical previous rows, matched pair counts and a station error within 0.0011 of the original root mean square error after rounding.

Query the public IOC sea level service for the Istanbul radar and two nearby gauges. Compare the station list with a second request around the last Istanbul report. Exercise the new delayed-reading and stale-report paths in a temporary archive. Run the compiled review pages in an isolated browser with the saved report files.

## Measured

Count sites and pairs with issued support by class. Verify date binning, units, quality and missing support with deterministic fixtures and available historical public inputs. Check all four tidal configurations and existing ledger and viewer tests. Do not access protected holdouts or tune the model.

## Results

The missing daily rows came from separate reporting paths. The ordinary river history was empty at Humboldt and in the Mississippi–Atchafalaya delta. Both already had matched tidal forecast readings. Combining them under a separate forecast type recovered 21 station-days in four regions. All 406 existing ordinary rows stayed unchanged.

Mississippi–Atchafalaya gained nine station-days with 832 independent matches. Root mean square flow error was 985.525 m³/s at Belle Chasse (288 pairs), 296.753 at Wax Lake at Calumet (288) and 344.219 at Morgan City (256).

Humboldt gained three station-days with 144 pairs at North Spit. Water level error was 21.081 cm. Venice gained three station-days with 143 pairs at Lido inlet and 23.641 cm error. Both are boundary checks.

The Bosporus gained six station-days with 509 regional matches. Error in the hourly water level change was 3.015 cm at Şile (288 pairs) and 1.014 cm at Yalova (221). Neither can stand in for Istanbul.

IOC returned zero Istanbul readings for 27–29 December. Its catalogue and the 3–5 December instrument series both ended at 13:45 UTC on 4 December. The older request returned 152 exact quarter-hour readings. A catalogue timestamp alone never generates a match. The new code checks for delayed observations at most once every six hours and revisits one missing date per region within the 30-day window.

All 29 Python checks and eight viewer checks passed. Four offline Chromium pages each showed three populated date cells. The browser verified the station rows, paired counts, absence of invented baseline bars and the Istanbul delay message. There were no page errors.

## Physics

The repair keeps the original gauge, channel and quantity. Only the three Mississippi–Atchafalaya flow gauges supplied independent interior checks. Two other gauges describe nearby water and two sit at a model boundary.

## Prediction

This was a coverage test. It reveals the errors of published forecasts. No model parameters changed and no new competitor or last-reading comparison was possible from these summaries.

## Decision

Retain the calendar repair and delayed-reading checks on the compute guest. Leave Istanbul unscored until its own observations match a published forecast. No solver promotion or deployment.

## Limitations

Three next-day dates cannot establish long-term skill. Samples differ by station and adjacent tidal readings are correlated. Errors have different units and must remain separate. The test does not estimate instrument uncertainty.

The published summaries permit calendar reconstruction for the next-day comparison only. Other leads were tested with controlled issued forecasts. No production archive, private observations, protected holdout or live deployment was used. Later public reports may rotate.

The IOC timestamp identifies a reporting gap. It cannot establish whether the instrument, transmission or upstream publication failed. A separate Turkish portal did not respond during this check. Actual late recovery was tested with a fixture. No nearby gauge, interpolated reading or historical sample was substituted.

## Reproduction

Use the repository version containing this record, or apply the decompressed candidate patch to 1194c3aae756e811de8766539a78a645bff24d0e and supply the attached validation files under tools/validation/score_coverage_20261230. Use the project Python environment and UI dependencies.

From the repository root, set SCR to a scratch directory. Run python tools/validation/score_coverage_20261230/check.py "$SCR" --published-copy. This verifies eight bundled public report hashes and recomputes all calendar results. The IOC summary is reused in this mode. To recheck the radar independently, supply the original files as <input key>.json using URLs and hashes in receipts.json and omit --published-copy.

Run python -m pytest -q python/tests/test_tidal_{calendar,history,scores}.py python/tests/test_ledger.py and node --experimental-strip-types --test ui/src/ui/review/{tidal,scorecard}.test.ts in Bash. The nightly integration check skips the model subprocess while exercising the actual store, ledger and report writes in a temporary directory.

From ui, run ./node_modules/.bin/vite build --outDir "$SCR/dist". Export SCR, SHELL_BIN for the Chromium headless shell and CARD for the local 2.1.4 scorecard. From the repository root run python tools/validation/score_coverage_20261230/review.py with Playwright installed. All browser requests are intercepted locally.

## Record history

- 2026-12-30 · Registered on the private compute guest before evaluating any new result. The triggering observations came from the 2.1.4 release checks.
- 2026-12-30 · Completed on the private compute guest. Verified the real public next-day calendar, a simulated late radar recovery and the four local browser reports. Retained the reporting changes locally.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-score-coverage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-score-coverage-20261230.json)
