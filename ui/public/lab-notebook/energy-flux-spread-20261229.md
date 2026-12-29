# Should forecast ranges widen as the tide strengthens?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-spread-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing more scatter at faster speeds modestly improved the six newest external sites. No increase in spread was supported at the four Bay instruments.

## Question

A small sample of similar tides produced narrow ranges. Can we use the entire week and scale its paired errors by current strength?

## Method

For the signed and interacting tide fits, estimate a nonnegative intercept and slope for squared two-layer forecast error as a function of squared mean horizontal speed during the final pre-launch week. Use the nonnegative least-squares solution. Keep half the overall error variance as a stabilizing prior, with half from the fitted line. Standardize paired errors by this spread, then multiply them by the predicted spread at the target velocity. Separately rescale by predicted layer contrast instead of current strength. Use the same scoring rules as the unscaled week.

## Measured

Keep lower and upper errors paired. Use signed opposing currents, one layer at least 2 cm/s in each direction. Report 1 and 4 cm/s too. Use the sum of squared probability errors for three exclusive outcomes, namely lower layer positive, upper positive or no opposition. Compare to the prior observed rate at the instrument, no reversals, last reading when valid, sharp turning predictions and the joint control. Show station mean scores per earlier group, five-day and day-14 skill, pooled reliability by probability, hit and false calls at equal costs, and interval coverage. To retain for further tests, require lower mean probability error than history and direct calls across every group without a regression over 5% at any site against history. At least 80% coverage for nominal 90% ranges overall in each group. Separate a better probability estimate from a go or no-go warning. Require equal or more correct directional calls without more false calls to retain a warning. No deployment. Require lower signed probability error and improved 90% interval score against the entire week approach in every group. Keep point forecasts unchanged.

## Results

All 16 nonnegative slopes were zero for the two velocity fits and two spread rules across the four latest Bay sites. The signed estimate retained a probability error of 0.03523 and an interval score of 0.4050 m/s.

Speed scaling lowered the external error from 0.04748 to 0.04718 and the interval score from 0.4426 to 0.4332 m/s. Shear scaling improved the interval score further to 0.4282 but worsened the probability score to 0.04785.

The six earlier transfer sites worsened from 0.07516 to 0.07527 and 0.07529 respectively. The interaction model also failed to improve every group.

## Physics

The relationship between flow strength and recent errors was inconsistent across instruments. A nonnegative slope can reduce to the unscaled control.

## Prediction

No law reduced both probability and range scores across every group.

## Decision

Reject this rescaling. Keep the simpler paired-week distribution for independent evaluation.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-spread-20261229.json)
