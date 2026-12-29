# Can a similar tide tell us how much to trust the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-neighbours-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Restricting errors to similar-looking tides made the ranges too narrow in all four groups.

## Question

The forecast can miss a slack-water turn even when the faster parts of a tide are predictable.

## Method

Use the square root of the available residual count, rounded up, as the number of neighbours. Match the two forecast axial speeds, the mean transverse velocity and the forecast axial change over the nearest twelve scheduled minutes. Scale each by the sample spread in the pre-launch verification week. Resample paired velocity residuals only from the nearest neighbours, without looking up post-launch outcomes. Compare also with transplanting their actual velocities. Use identical clocks for the three tide fits. Retain both approaches even where they lose.

## Measured

Keep lower and upper errors paired. Use signed opposing currents, one layer at least 2 cm/s in each direction. Report 1 and 4 cm/s too. Use the sum of squared probability errors for three exclusive outcomes, namely lower layer positive, upper positive or no opposition. Compare to the prior observed rate at the instrument, no reversals, last reading when valid, sharp turning predictions and the joint control. Show station mean scores per earlier group, five-day and day-14 skill, pooled reliability by probability, hit and false calls at equal costs, and interval coverage. To retain for further tests, require lower mean probability error than history and direct calls across every group without a regression over 5% at any site against history. At least 80% coverage for nominal 90% ranges overall in each group. Separate a better probability estimate from a go or no-go warning. Require equal or more correct directional calls without more false calls to retain a warning. No deployment. Require lower Brier and interval scores than using the whole residual week and no weaker lower-tail coverage.

## Results

For the four newer Bay sites, matching earlier forecasts by speed and acceleration raised the signed probability score from 0.03523 to 0.04205. Reusing the actual velocities of those neighbours gave 0.03975. The historical rate gave 0.04110.

In the six newest non-Bay surveys the three methods scored 0.04748, 0.05532 and 0.05328. The same ordering held in the two earlier groups.

The nominal 90% ranges for local errors covered 57.4–68.7% of readings across groups. Transplanting measured velocities gave 70.2–78.9%. Full-week ranges covered 84.9–96.9%. The signed model’s interval score at the four Bay sites rose from 0.405 to 0.653 or 0.550 m/s.

## Physics

Forecast neighbours often come from a narrow part of a small number of cycles. The sample captured too little error variation.

## Prediction

The forecast was less reliable even at the same instruments and issue times. Both alternatives failed the specified coverage test.

## Decision

Keep the full calibration week as the reference and test a continuous relation between speed and error spread.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-neighbours-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-neighbours-20261229.json)
