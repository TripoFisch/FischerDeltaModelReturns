# Can a salt update survive a late or faulty meter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-delivery-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Withholding one hour of readings erased the first-day advantage of the latest salt measurement. Directly applying a single faulty reading made forecasts worse at most stations.

## Question

Does matching the water observed at launch still help if all inputs have to end earlier, or one reading is unreliable?

## Method

Use only the previously studied 13 pairs of 43-station historical clocks. Rebuild the equal lag and guarded echo forecast from each eligible history. Repeat at exact launch, at one hour and six hours earlier with all input windows moved back and the forecast advanced to exactly the original verification times, and at launch with only the last finite reading raised by 30 percent as a stress test. Include the same holding and single reading offset references at each cutoff. Check that nominal inputs reproduce the frozen point estimates and original eligibility before scoring.

First alternative uses the median of the last hour of mismatches from a backwards projection of the forecast slope, requiring four of five observations. Relax over half a 12.4206 hour tide. The second tests a moving front. Infer a bounded time correction of at most one hour from that mismatch and the local slope only when forecast and observed slopes agree. Move the wave in time and relax the shift over one tide. No under-zero conductivity or observation after the cutoff. Freeze forecast hashes in a separate process from observation checks.

Check day-one RMSE and absolute error first, then days one to five, day 14, whole windows and the earlier starts. Keep calendars separate and count lost support. Require gains in both metrics across later calendars, no reversals at earlier starts or delayed inputs and no individual deterioration over 5 percent for adoption. Do not claim genuine operational delivery times. For the historical competitor subset use identical five-day and full-window clocks and verified target counts. Show holding, hydraulic, station, midpoint and QUAL scores with the five better located sites apart from all seven. No promotion from those replay comparisons.

## Measured

Equal-weight site-start errors in µS/cm under the dense rule, counts and coverage. Competitor subsets only where observation timestamps match existing records.

## Results

On 210 dense 2026 station starts, immediate day-one RMSE fell from 281.75 to 279.51 µS/cm using the short offset. With a one-hour delay it rose from 284.38 to 290.17. The same reversal occurred on 111 starts in 2022 and 2023. Six-hour withholding changed which starts qualified, adding 21 and removing two over all clocks.

Raising just the last input by 30 percent raised the recent offset error to 407.25 versus 288.17 for the equally disturbed control. A median update and a bounded phase shift held errors to 293.37 and 292.09. Neither helped the recent unperturbed first day. All four approaches scored 483.97 on day 14.

On the 21 matched historical starts the unmodified station and corrected hydraulic midpoint scored 529.14 versus 860.91 for DSM2 QUAL at five days and 579.08 versus 859.41 at 14 days. It won 17 and 19 times respectively. Across the 15 better located comparisons, the 14-day midpoint scored 486.78 versus 616.17. The station forecast alone scored 672.03. Both remaining midpoint losses occurred at Collinsville.

Repeated all 104 sets of predictions and five score files identically. The original eligible estimates reproduced across 883 station starts. Withheld sensor values were replaced with extreme values in two tests. Every prediction remained unchanged.

## Physics

The local reading samples a moving salt gradient. A missing hour changes both the fitted tide and the value of a short update. Moving an existing wave cannot recover a missing background level.

## Prediction

The small average first-day improvement requires timely, credible readings. Hydraulic reconstructions use information that can arrive after issue. The midpoint comparison cannot establish an operational lead over DSM2.

## Decision

Reject direct last-reading, median and front timing updates for operational use. Retain the delay test as a control. Investigate why the hydraulic adjustment worsens Collinsville when the raw replay is already close to QUAL.

## Limitations

Artificial outages and disturbances do not quantify the site's instrument uncertainty. The hydraulic forcing differs between replays. Reused dates are development checks. No new protected clock or live prediction.

## Reproduction

Run the delivery guide against the previously released historical clocks. The four prediction digests must match before the verification process reads targets.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Refit all predictors on each permitted cutoff and repeated the locked forecasts. Verified competitor counts, control errors and midpoint scores against the previous paired records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-delivery-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-delivery-20261230.json)
