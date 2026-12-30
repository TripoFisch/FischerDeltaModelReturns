# Do last year's seasonal water patterns transfer across the two Bay marshes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-calendar-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A previous-year seasonal map cut the total number of mismatches at Liberty but increased false water. At McCormack-Williamson it lost to a simpler annual vote. None of the three seasonal rules met both safeguards.

## Question

Can prior-year observations distinguish the next year's wet and dry positions more reliably than the fixed shoreline, without model inputs from future days?

## Method

Use all 1,500 archived positions at each of Liberty and McCormack-Williamson. Allow only the four 2025 scenes as predictors of those four months in 2026, on every interpretable centre in the 2026 scene. No fill of later labels. Contrast each candidate with the current fixed map and a static prior-year majority. Split dates and sites explicitly. The existing conservative additions used 2025 and already checked 2026, so all results remain descriptive.

Compare a same-month centre label, majority water in the 3-by-3 previous-year window requiring at least five valid neighbours including the centre when valid, and a seasonal prior over the previous February/March or July/September pair of neighbourhoods requiring at least nine clear cells. All ties and thin evidence fall back to a prior-year majority of the four centre labels, then the original pre-addition mask on ties. No threshold fitting. Preserve separate false wet, false dry, missing and fallback counts.

A candidate must reduce total mistakes versus both references in both places and at least three dates per place, without more than five percent additional false water in either place. Also show the consequence of a one-pixel location uncertainty on matched supports. No map promotion with reused scenes. If transfer fails, quantify the changing water count separately from spatial arrangement.

## Measured

Paired same-position mistakes by direction, date and source, clear counts, class imbalance and minimum unavoidable water count mismatch.

## Results

Of 5,990 interpreted Liberty position-dates, the fixed map missed 954 and the prior annual vote missed 265. Same-month, neighbourhood and two-month seasonal votes missed 226, 232 and 215. The seasonal candidate increased false water from 19 on the fixed map and 60 on the annual vote to 140.

Across 5,652 interpreted McCormack-Williamson comparisons the fixed map missed 651 and the annual vote missed 307. Same-month, neighbourhood and seasonal votes missed 315, 327 and 316. The seasonal vote generated 310 false water calls and six false dry calls. At least 304 of its 316 errors follow from predicting the wrong total number of wet positions on those dates.

Each alternative won against both references in only two of four months at each marsh. At full neighbourhood coverage a one-pixel shift produced 215 to 307 errors for the Liberty seasonal candidate and 194 to 289 for McCormack-Williamson, including the unshifted tests. Two passes reproduced all counts.

## Physics

Scene-to-scene changes in total apparent water can dominate boundary placement. A previous calendar month cannot encode today's river stage, local drainage or ground elevation.

## Prediction

Retrospective 2025-to-2026 transfer with recycled scene dates. This comparison tests map labels only. Both years have been examined before.

## Decision

Reject the calendar rules as replacements for the fixed mask. Check the physical ordering of inundation against surveyed ground and documented openings. Keep the separate false-water counts.

## Limitations

Images have been examined before and interpretation can vary by vegetation. This is a map classification stress test, not a future gauge forecast. No new dates or input retrieval.

## Reproduction

Put the bay_marsh_residual_water_20261230 study on PYTHONPATH. Run forward.py with the same two arguments as season.py after recreating the archived atlas, and compare season/transfer.json with the saved counts.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Held the shoreline fixed after both seasonal alternatives and a local spatial vote failed the safeguards.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-calendar-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-calendar-transfer-20261230.json)
