# Does the incoming freshwater rule work on other dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-front-holdout-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

An earlier week of falling river flow confirmed that upstream freshwater matters. Errors in the amount of salt fell markedly, yet the original forecasts at the three available sites still beat the reconstructed signals.

## Question

Does the earlier freshwater background improve an unmonitored salt forecast when river flow changes?

## Method

Withhold full sites, repeat the frozen transfer methods on December 9–16, and separate pier clocks and positions without introducing their measurements.

Compare each pier at its own position and observation time. Separately hide recent upstream releases to test how an interruption affects the freshwater constraint.

## Measured

Twelve 48-hour starts over December 9–16 gave 2,655 unique hourly salt values at fifteen gauges. The two San Francisco piers supplied 179 matched differences two minutes apart.

## Results

With the local gauge withheld, adding the upstream background and the local tide phase lowered typical error from 3.98 to 1.83 psu. The older-mean rule added only 0.0012 psu improvement on the actual dates. Every restart had recent upstream readings.

The latest rule improved salt error at 11 gauges and timed 278 of 380 strong changes within three hours, up from 273. Three-hour change error worsened by more than five percent at China Camp, Pier 15, Benicia and Dumbarton Bridge.

Separate weights in the same wet triangle brought error in the measured difference from 0.575 to 0.576 psu. The location correction cannot explain why the two pier readings differed.

On matched hours, the original forecasts beat the reconstruction at China Camp, Pier 15 and Antioch. Every original holding was preserved. No holding was available at Pier 15.

In a separate stress test, withholding six hours of incoming releases removed all fresh-side support on twelve starts under the strict rule and eight under the older-mean rule. Ending the residual window at the last actual reading recovered every start and reduced error from 3.96 to 1.83 psu. The test simulated an interruption.

## Physics

The upstream contribution transferred between weeks, while the same triangle did not resolve the measured pier difference. The role of recorded layer depth remains open.

## Prediction

The gain in average salt was substantial. Changes over three hours and the missed independent gauges prevent acceptance.

## Decision

Keep all operating and prospective forecasts unchanged. Look for actual publication interruptions under faster changes in river discharge and verify the two instrument heights.

## Limitations

These dates are separate from the first salt front comparison. They were used as earlier history and in unrelated studies. Archived pressure fields have no certified retrieval times, and earlier unadjusted quality fields were unavailable.

The exact issue match precedes each new reconstruction by 105 to 285 minutes. It cannot establish competitor skill. Two nearby sensors can differ because of height, time, calibration or local flow.

## Reproduction

Run checks.py in the linked folder for public checks. The private audit reproduced 180 original reconstructions, 36 prior issue series, 720 delay cases and both complete score files.

## Record history

- 2026-12-31 · Registered before scoring this earlier interval. The outflow dates and sensor coordinates were inspected to establish support.
- 2026-12-31 · Registered controlled incoming publication gaps separately after the original test had no full upstream outage.
- 2026-12-31 · Reproduced the independent calendar, original issues and delay test, then retained the existing model after the change and pier checks failed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-front-holdout-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-front-holdout-20261231.json)
