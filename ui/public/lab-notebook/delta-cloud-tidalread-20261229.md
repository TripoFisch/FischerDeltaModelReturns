# Can a point forecast use the model for low-frequency flow and the gauge for the local tidal swing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tidalread-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Replacing the modeled swing with an earlier measured tide hurt average gauge accuracy.

## Question

A point in a side channel sees local exchange. The coupled model can be closer on the size of the freshwater flush than on its phase at that point.

## Method

Use only seven days of readings to estimate two lunar-day harmonics per meter. Approximate the model daily background by collapsing its own forecast with a 25-hour filter, truncating the model window at the ends, then add the earlier observed tide. Compare with model daily plus no tide, dominant cycle only, and a phase-shifted residual. Attenuate daily tide exponentially over three days as one separate control. This is an observation product. A centered filter may look ahead only in model predictions that already exist at issue.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

On all 233 starts the model’s centered 25-hour mean alone raised RMS error from 433.93 to 562.17 µS/cm. Adding the earlier two-harmonic tide raised it to 589.34. The stronger frequency alone gave 499.34 and a 15-minute shift gave 587.51.

Decaying the observed oscillation over three days gave 545.97. The full tide nevertheless improved 132 individual starts. On day 14 its mean was 617.73 compared with 434.73 originally.

At 230 starts the method actually ran. The remaining three used the unmodified estimate. Local station history was never fed to the physical model.

## Physics

The measured oscillation can depend on changing flow and salinity gradients. A fixed tide replaces some useful time-dependent structure.

## Prediction

More than half the starts improve with a larger cost on other gauges.

## Decision

Reject this replacement and test a slower background offset and a relative-variability treatment.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tidalread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-tidalread-20261229.json)
