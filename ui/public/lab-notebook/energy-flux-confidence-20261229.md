# What are the odds that two layers flow in opposite directions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-confidence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping paired errors from the previous week lowered the average error in reversal probabilities by 24.8% against historical frequency. It missed many events as a warning.

## Question

Can paired current errors from a week before launch distinguish a near miss from evidence for a reversal?

## Method

Withhold the last seven pre-launch days from a 21-day tide fit. Record the paired residual velocities for the joint slack model, signed turning model and interaction between daily and twice-daily tides. Add every residual pair to the corresponding 28-day forecast. Count three outcomes with equal sample weights. Take the 5th and 95th marginal percentiles as the 90% ranges, scoring width plus twenty times either tail miss. Retain biases rather than centring the residuals. Primary method is signed turning.

## Measured

Keep lower and upper errors paired. Use signed opposing currents, one layer at least 2 cm/s in each direction. Report 1 and 4 cm/s too. Use the sum of squared probability errors for three exclusive outcomes, namely lower layer positive, upper positive or no opposition. Compare to the prior observed rate at the instrument, no reversals, last reading when valid, sharp turning predictions and the joint control. Show station mean scores per earlier group, five-day and day-14 skill, pooled reliability by probability, hit and false calls at equal costs, and interval coverage. To retain for further tests, require lower mean probability error than history and direct calls across every group without a regression over 5% at any site against history. At least 80% coverage for nominal 90% ranges overall in each group. Separate a better probability estimate from a go or no-go warning. Require equal or more correct directional calls without more false calls to retain a warning. No deployment.

## Results

Across 30 instruments and 100,791 paired instants, the three-outcome probability score fell from 0.06348 for the historical frequency to 0.04774 for the weekly estimate. The direct turning forecast scored 0.06783. A lower score means less squared error in the predicted chances of each direction or neither.

The weekly estimate improved 29 of 30 instruments against their historical frequencies. The largest loss was 1.15%. In the four newer Bay instruments the score fell from 0.04110 to 0.03523. All four groups improved at 1, 2 and 4 cm/s. Across all stations the first five days improved from 0.07632 to 0.05935 and day 14 from 0.05452 to 0.03703.

Nominal 90% ranges covered 91.1% of individual readings on average. Group coverage ranged from 84.9% to 96.9%. In the lowest probability bin, the model expected 34 opposing pairs but encountered 99. In the 10–20% bin, 724 were expected and 585 occurred.

At 2 cm/s choosing the most likely outcome reduced false warnings from 1,296 to 427, including wrong signs. It also reduced correct warnings from 1,255 to 703 out of 3,384. The four newer Bay sites fell from 88 correct to nine.

## Physics

The timing uncertainty in the two layers is linked. Counting signed outcomes after adding the measured error pairs recognizes that link.

## Prediction

The probability and range checks passed for development. A high-confidence call missed too many reversals. The ranking of a probability forecast does not establish the accuracy of each probability bin.

## Decision

Retain paired residuals as a candidate for a genuinely new survey. Reject equal-cost warnings as a replacement for direct detections.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-confidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-confidence-20261229.json)
