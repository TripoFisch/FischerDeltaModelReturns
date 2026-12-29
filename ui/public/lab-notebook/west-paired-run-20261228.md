# Can the correct gauge and both supply routes work together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-paired-run-20261228.html) · Delta salinity · 2026-12-28 · completed

Both changes survived the joint run. The main gains were better week-two estimates at Emmaton and smaller full-run errors at Dutch Slough.

## Question

Can both successful candidates survive the full transport replay together, including the other 41 stations, both focus gauges and the eight excluded sites?

## Method

Apply the original both-route restart at Dutch Slough plus the fixed arm sampling position at Emmaton to each frozen case. Run full transport again. Verify that the original observation option reproduces all 43 both-route series to 1e-5 and the new sampling is the only difference. Require both earlier objectives on the joint result against the common prior-tide reference. Include day 14 and absolute changes at individual stations. Check the effects of enabling each in the presence of the other. Inspect all reversals against the held value. Summarize across geographic groups without averaging the original scale of salt errors across the estuary.

## Measured

A joint local research default must pass both original target tests plus the global rules. Veto if any held-out station worsens more than five percent on day 14. Require the two changes to retain their direction when compared to either constituent at the treated site. Preserve and report residual errors including holding losses and support. Follow up by running relevant solver, forecast and region regression tests. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

Full-period errors fell in 105 of 233 supported cases, rose in 33 and were effectively unchanged in 95. The mean paired reduction was 0.85%. The largest full-period increase was below 0.09%.

Full-run wins over holding rose from 94 to 95 of 231. The excluded gauges stayed at 23 of 48 for the whole run. Week-two wins rose from 102 to 104 overall and from 21 to 23 among excluded gauges.

The two week-two reversals were both at Emmaton, in the October 18 and November 2 windows. No excluded station lost more than 5% on the final day.

## Physics

With junction sampling restored the transport reproduced the two-route arm within the frozen tolerance. Each change passed its own test in the presence of the other.

## Prediction

The changes complement each other but the regional improvement is small. The combined configuration still loses to holding in most full runs.

## Decision

Retain the pair as the control for the bounded pool test.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

These repeated dates have already informed model development. The sampled branch represents a single cross-section average.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Retain the pair as the control for the bounded pool test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-paired-run-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-paired-run-20261228.json)
