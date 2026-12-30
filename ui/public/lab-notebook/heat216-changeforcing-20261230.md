# Is averaging air before solving the water equations equivalent to averaging predicted water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeforcing-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Averaging two weather estimates before simulating the water improved temperature levels and daily changes at both gauge groups. The results still depend on which weeks we include.

## Question

Can persistent daily air departures improve the weaker 24-hour changes without sacrificing the water temperature estimate?

## Method

With signed daily air errors the locally estimated persistence gave a small gain, and it did better in the later week. Holding water history constant, compare changing the input to the heat solver with combining separate solutions. Dew-point saturation, net exchange and relaxation can make the two operations differ.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

With fresh temperatures the primary error fell from 0.5066 to 0.4877°C at six sites and from 0.6740 to 0.6510°C at ten. Holding missed by 0.8469 and 0.9832°C. The unadjusted water under the same weather missed by 0.7998 and 0.9434°C. Joint wins were seven of seven and six of seven launches, and five of six and ten of ten stations.

For 24-hour changes, errors fell from 0.2471 to 0.2439°C and from 0.3531 to 0.3482°C. Under four hours of reporting delay, the full-window temperature errors were 0.5139 and 0.6763°C. The last supported part of day 14 with fresh reports reached 0.5609°C at six and 0.8127°C at ten.

At the ten thermometers, the middle 95% of resampled launch differences in levels compared with the paired estimate spanned −0.0436 to −0.0049°C. For changes the range was −0.0123 to +0.0004°C. The fresh level gain also held for the five added stations present at every launch. At two separately located sensors with one launch apiece, temperatures worsened.

The direct air mean of the earlier members gave 0.4978 and 0.6670°C. Averaging two full thermometer reconstructions with the new air and regional weather gave 0.4930 and 0.6543°C. Using the new persistent air alone gave 0.5145 and 0.6543°C. The largest relative heat-budget error in 21 direct replays was under 3.7 parts per billion.

## Physics

The physical replay used each air field before solving for heat exchange. Local damping, the tendency transferred from other channels and the response to daytime heating are nonlinear. Combining air inputs and combining the finished forecasts need not give the same answer.

## Prediction

The temperature levels were promising, especially at the added gauges. The small daily-change advantage could disappear with launch selection. The observed score is for a thermometer prediction, distinct from the simulated channel average.

## Decision

Retain the single-solve air method for clock, missing-donor and sensor sensitivity checks. Do not replace the operational model or its scorecard.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeforcing.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:43:34.215611+00:00.
- 2026-12-30 · Retain the single-solve air method for clock, missing-donor and sensor sensitivity checks. Do not replace the operational model or its scorecard. Recorded at 2026-12-30T18:55:16.880222+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeforcing-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeforcing-20261230.json)
