# Explaining a salinity ranking change as observations arrive

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-verification-update-20261206.html) · Delta salinity · 2026-12-06 · running

The real 05:05 UTC scheduled capture expands support to 39 pairs. All original seven and prior nineteen observations and fixed-support scores remain unchanged. Aggregate rankings shift again with newly available support; no forecast, baseline or QA rule changed.

## Question

Did the apparent ranking change reflect revised observations or changed support, and what remains true on the fixed earlier sample?

## Method

Inspect the actual installed finite verifier, its main-commit deployment receipt, source permissions, resource limits and next scheduled run without changing it.

Compare immutable T03 and T04 captures separately for original and supplemental pre-origin baseline versions; preserve exact common masks and actual receipt times.

Partition added cells by old/new stations and already/newly elapsed times, compare accepted values on the fixed intersection, and decompose MAE changes into support losses, revisions and expansion.

Retain the actual 05:05 scheduled capture and separately compare T03/T05 and T04/T05 using the same declared partition rule; preserve both earlier executed source files and receipts.

## Measured

T03 received at 03:57:09 UTC with cutoff 03:45: seven accepted observations, two original-baseline pairs and seven supplemental-baseline pairs.

T04 received at 04:24:41 UTC with cutoff 04:15: nineteen accepted observations, four original-baseline pairs and nineteen supplemental-baseline pairs; accepted targets span 03:15–04:00 UTC.

Actual deployed source is main 0947a50229c36e3c7305c8599eb53cc81212a7bb; the active timer's next run was 05:05 UTC at inspection. One CPU, 2 GiB, zero swap and one numerical thread are enforced for the verifier.

The installed timer actually ran successfully at 05:05:00 UTC, cutoff 05:00: 39 accepted observations, six original-baseline pairs and 39 supplemental-baseline pairs. Its next run was 06:05 UTC at inspection.

## Results

All seven earlier accepted observations remain identical: zero losses and zero accepted-value revisions. Their MAE remains free/native 368.288, once initialized 372.054 and 25-hour mean 227.758 µS/cm.

The twelve added pairs comprise eight delayed readings at already-elapsed targets and four newly elapsed readings. Six additions are at new stations: PCT four, MDM one and JER one.

At T04, expanded nineteen-pair MAE (µS/cm): free/native 300.962, once initialized 316.797, persistence 1,320.474, 24-hour repeat 343.842 and 25-hour mean 1,351.876. The changed aggregate reflects support expansion, not improved predictions.

At T04, pCT supplies 71.3% of persistence absolute error and 83.2% of mean absolute error. Its frozen mean is 16,145.135 µS/cm while the four newly verified observations fall from 11,323 to 10,323.

At T04, initialization worsens OBI, PCT and ANH. Western nine-pair MAE improves 517.721 to 501.570; interior ten-pair MAE worsens 105.880 to 150.501. Original baselines remain a separate four-pair ANH comparison.

The original T03/T04 comparison audit passes 3,379 scalar checks across 220 panels and 709 overlapping harm records. Five focused tests pass. The installed normalization function is unchanged from the original capture.

T05 preserves all earlier seven and nineteen accepted values, with zero losses or accepted-value revisions. Its twenty additions since T04 comprise fifteen delayed readings and five newly elapsed readings, all at existing stations.

T05 expanded 39-pair MAE (µS/cm): free/native 226.738, once initialized 223.358, persistence 896.256, 24-hour repeat 245.821, 25-hour mean 850.373. Once ranks first after expansion but still harms both fixed earlier samples; this is another support effect, not a changed prediction.

T05 western 16-pair MAE is free 400.529 and once 370.747; interior 23-pair MAE is free 105.839 and once 120.826, with 24-hour repeat better at 102.304. Initialization still worsens OBI, PCT and ANH.

The full T05 independent audit passes 32,103 checks. Separate T03/T05 and T04/T05 comparisons pass 3,752 and 3,607 checks. Every station/lead panel and all 72 original / 267 supplemental harms are retained.

## Physics

Frozen physical branches and station operators are unchanged. This experiment explains observation-support effects; it adds no new physical correction or conservation claim.

## Prediction

Aggregate ordering changes as new stations and times enter. Fixed earlier support is unchanged across all three captures. Only 15–105 minutes of lead are observed; this does not establish general forecast skill or justify promotion.

## Decision

Keep the installed finite schedule and unchanged predictions. Retain every future observation vintage, compare fixed and expanded supports, and report revisions separately before drawing skill conclusions.

## Limitations

Only 39 station-time pairs at seven sites are supported, from 03:15 through 04:45 UTC. PPT remains absent, PCT has no new reading after 04:00, and no daily mean or classified storm outcome qualifies.

At the 05:00 cutoff, 25 elapsed station-times remain unavailable and 1,260 target timestamps / 10,080 station-times are still unelapsed. The final 19 hours of a full 14-day horizon are unavailable.

The real 05:05 run succeeded; later scheduled outcomes remain pending. No extra request or fabricated clock was used.

MAE contributions share stations and adjacent times; panel and harm counts overlap and are not independent events.

## Reproduction

Run the package's read-only scalar audit against retained raw receipts and immutable prior forecast arrays; it also verifies unchanged normalization and all capture-member hashes.

For each later completed scheduled capture, retain a new explicit receipt pair and separately versioned plan/output, then update the notebook with exact station/time support, both baseline versions, revisions, all harms and pending targets.

## Record history

- 2026-12-06 · Read-only inspection confirmed the finite verifier installed after merge to main at 04:24 UTC. A separate compute diagnostic at 04:38:55 UTC explained the T03/T04 ranking change entirely through support expansion. Prior evidence, forecasts, baselines and the installed service remain unchanged.
- 2026-12-06 · The actual scheduled 05:05 UTC capture completed successfully under unchanged main-pinned source. A new retained observation vintage and separate T03/T05 and T04/T05 comparisons showed no accepted-value revisions; support expanded from nineteen to thirty-nine. Independent audits passed. Prior results and operational settings remain unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-verification-update-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-verification-update-20261206.json)
