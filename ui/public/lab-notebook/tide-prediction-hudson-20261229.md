# Does the longer lunar estimate work in a different estuary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-hudson-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

At the Hudson entrance the frozen method cut two-week error from 0.2607 to 0.1321 m/s and found all 51 eligible turns. Velocity improved at all three Bay sites too.

## Question

The 28-day fit with N2 and Q1 improved velocities in 27 of 27 development periods. Does its performance transfer to the Hudson entrance, and how does it handle new Bay reversals?

## Method

Freeze the seven-frequency two-layer fit with 28 days of prior measurements. Compare with five frequencies on the last 14 and all 28 days, the seven-frequency fit on 14 days and the last valid scheduled sample when present at issue. Use the published NOAA NYH1927 data for September 1–28, 2019 to forecast September 29–October 12, previously unseen. Use the three 2013 Bay surveys, July 30–August 26 leading into August 27–September 9. Treat August 27–28 as previously examined. Use exact agency timestamps and the same sampled depth halves, dropping the most exposed bin. Check alternative inner bins and ±10 degrees in the flood heading, and one full day without updates. No refitting after inspecting results.

## Measured

Each 14-day window needs 80% joint coverage in each fortnight. Compare per-layer velocity error, first and second weeks, final day, daily RMS, misses, false opposed currents, jointly matched onset and missed-turn penalty for both directions. Improvement must hold at the outside site and in the Bay, including no excess misses, no 5% loss at any site or last day, and no timing penalty regression. Preserve nonconforming cases. No tuning or replacing the primary method.

## Results

The Hudson baseline missed 11 of 26 floods and four of 25 ebbs. With a 90-minute penalty per missing event, flood error fell from 55.29 to 17.95 minutes and ebb from 57.49 to 17.80. Day 14 fell from 0.2384 to 0.1452 m/s against the original control. The five-frequency fit with 28 days gave 0.1329 on day 14.

Roe Island, Carquinez and Middle Point full-period errors changed from 0.1819, 0.2736 and 0.2007 to 0.1277, 0.1834 and 0.1387 m/s. Their missed turns fell from 18 to eight. All four sites improved under each sensor and history stress.

False opposing samples at Roe Island increased from 113 to 134 and at Carquinez from 66 to 92. They fell from 65 to 63 at Middle Point and 192 to 68 in the Hudson.

## Physics

The same astronomical frequencies transferred when each instrument supplied its own earlier velocity history. Depth differences remain harder to recover than the tide’s direction.

## Prediction

The forecast passed its primary full-period velocity and missing-turn comparisons. One Hudson issue does not measure transfer across years or storms.

## Decision

Keep the longer lunar prediction as a research benchmark. Investigate excess opposing flows before using it to drive transport.

## Limitations

The competing methods use the same station’s previous observations. No data were pooled across stations. Neither the comparison nor the uncertainty stresses represent a demonstration against another operator.

One out-of-area issue is an independent transfer check, not regional proof. The Bay periods overlap other measurements studied earlier. This reconstructs a forecast using archived inputs, not the original operational record. These point forecasts do not transport salt. Neither DSM2 nor a like-for-like operational two-layer forecast is available at the same instruments. Preserve 2023 as a separate reserve.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-hudson-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-prediction-hudson-20261229.json)
