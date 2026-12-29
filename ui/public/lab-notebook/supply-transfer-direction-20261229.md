# How often does the older salt discrepancy persist, reverse or overshoot?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-direction-20261229.html) · Delta salt supply · 2026-12-29 · completed

At 19 of 22 matching gauges, the November 2 mean error still pointed the same way in the later December records. The correction reached only two stations. Almost all its benefit came from Bacon Island.

## Question

After a further fortnight without overlap, do the earlier local sign and the actual donor adjustment point the right way?

## Method

On the published December development ledger keep one forecast per station and actual observation time. Use the most recently published eligible forecast, and repeat with the earliest. Match by station code and channel. Require 24 distinct readings over at least two starts.

Compare the sign of the November 2 mean error with the separate November 19 window and the December readings. In the stricter check, wait until December 17 at 12 UTC before admitting issues or publications. This leaves another full fortnight after the November 19 comparison closes.

At each changing meter separate moving in the wrong direction from moving in the right direction but passing the measured value. A crossing counts as harmful only if the resulting distance from the measurement is greater. Earlier errors at the target are used here only after the donor corrections were frozen.

## Measured

Previous sign persistence at matched meters, changed stations and readings, wrong-direction moves, crossings and error magnitudes.

## Results

On 8,273 distinct December station readings, using the newest eligible forecast, 19 of 22 station means agreed in sign with November 2, and 17 with November 19. Fifteen stations kept the same sign through both earlier windows and December. The earliest eligible forecast gave 18, 16 and 14 respectively. This measures persistence of a local error, not the skill of a neighboring meter.

Only Bacon Island and Hood changed under the original two-donor rule. Of 757 affected readings, 474 improved and 283 worsened. The shift pointed away from the reading 199 times and crossed too far 84 times. Another 201 crossings improved the result. Using the earliest available forecast, 542 of the same 757 readings improved.

At Bacon Island, 305 of 378 newest forecasts improved. Root mean square error fell from 65.89 to 32.47 µS/cm. All 73 failures were overshoots. At Hood, the change from 13.158 to 13.152 µS/cm conceals 210 worse readings out of 379. Hood accounted for all 199 wrong-direction moves.

On the stricter subset of 4,775 distinct readings, 16 of 22 station means kept the November 19 sign. The correction improved 328 of 437 changed readings, moved the wrong way 50 times and overshot harmfully 59 times. The earliest forecast improved 379 of 437. The two December selections partly overlap.

Using the preceding tidal excursion as a distance limit reduced harmful crossings from 84 to 21 in the larger newest-forecast set. Wrong-direction moves stayed at 199. Two stricter pairing tests changed no December reports and provide no evidence of transfer.

## Physics

The error at a meter can outlast two weeks. Even then, a signal from another channel can differ in magnitude or direction. A shorter movement scale can limit an overshoot without solving the source mismatch.

## Prediction

The sign screen merits a controlled source experiment. The totals are largely driven by one gauge, and the registered station and lead failures in the regional checks still apply. This is a diagnosis on reused forecasts.

## Decision

Keep the original model and reject automated use of the discrepancy. Preserve Bacon Island as a separate source-tracing question and Hood as an adverse test. No code or forecast was activated.

## Limitations

Two later selections overlap each other. November is available as prior station moments. December has a different control. The previously studied historical ledger cannot establish independent forecast skill.

## Reproduction

Run python -B direction.py after freezing all six candidates. Selection hashes and unsupported counts are in direction-report.json.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified 22 stations on both December selections. Each forecast choice has a distinct-key receipt. No missing source or private period was substituted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-direction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-direction-20261229.json)
