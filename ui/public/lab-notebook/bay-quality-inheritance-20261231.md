# Can the local water history correct the salt supply without losing the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-quality-inheritance-20261231.html) · Forecast verification · 2026-12-31 · completed

At China Camp a local four-tide estimate more than halved the salt error in the extended forecast. It still needs independent verification. The temperature improvement did not transfer to every gauge.

## Question

Which is more transferable into week two, the last source cycle, the local water cycle or a combination?

## Method

Use only the latest earlier published baseline snapshot before each forecast cycle, after verifying the digest and timestamps. Fit a constant plus diurnal, semidiurnal lunar, K1 and O1 components to 14 days of prior water at each gauge, using S2 instead of the nearly coincident diurnal solar and K1 pair. Use the four frequencies M2, S2, K1 and O1. Require 96 observations over seven days with a reading within six hours and a 25-hour recent mean from at least twelve readings spanning 18 hours. Bound fitted values by the past 14-day range. Compare to holding the latest earlier value, and to the recorded same-issue holding comparison on its own matched subset.

Lock the original issued continuation and the prior bounded source fit as references. Test the local fit, local tides shifted to the most recent 25-hour residual mean, source swings on that residual-adjusted local background and a blend with local weight equal to the fraction of prior station variance explained by the fit. Anchor alternatives at the last source value over the same six-hour handover. Include the unaltered issued series for unsupported cases. Report common support, separately by meter, lead and time half, and repeat counting each reading once with the earliest forecast. Use only temperatures and salinities past the source and past day two.

Require lower issued and latest-value error on matched support, lower issued error in both issue halves and on day 14, no station more than 5% worse than issued, and no increase in either kind of China Camp thermal window error. Do not change the map or fish screens.

## Measured

Temperature and salinity RMSE, same-reading sensitivity, paired coverage, changes in missed and extra windows.

## Results

75 of 336 station issues met the earlier-history rules. For salt only China Camp qualified. There were 996 forecast pairs from 21 issues covering 292 distinct observations.

Days 3–14 salt RMSE at China Camp fell from 2.913 to 1.317 PSU. The earlier hold scored 2.347 and the recorded same-issue hold scored 2.028. With each measured time counted once the new error was 1.228 versus 2.814 issued. Day 14 fell from 3.189 to 1.636 across 74 pairs. Both time halves improved.

At the 11 eligible temperature gauges, blending the source and shifted local cycles cut 2,561 matched errors from 1.480 to 1.096 °C. The issued result at China Camp improved from 2.057 to 1.278 °C. Missed windows fell from 77 to 72 and extra windows from 464 to 214.

Collinsville worsened from 0.572 to 0.914 °C and Richmond from 0.374 to 0.502. The regional temperature change failed. Using the local tides alone also hurt pooled temperature, rising to 1.928 °C.

## Physics

A repeatable local tidal signal is a useful salt benchmark at this station. A tide fit does not model freshwater inflow, density exchange or the shallow heat budget.

## Prediction

The salt estimate passed on one station. No second Bay salinity station met the earlier snapshot requirement. The temperature result hides material losses.

## Decision

Freeze independent future tests of both signals, including the marshes. Keep the public forecast and fish settings unchanged.

## Limitations

Station-specific reconstruction is a diagnostic for water properties at gauges. It cannot be applied as a physical cell update. Coverage and interpolation within the first source hours can vary.

## Reproduction

Use python tools/validation/bay_quality_inheritance_20261231/inherit.py STORE OUTPUT.json. Eligible tables compare like pairs. Fallback tables preserve issued values wherever support is missing, including for the earlier-hold column.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Retained the salt hypothesis for independent tests. The broad temperature estimate failed its transfer requirement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-quality-inheritance-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-quality-inheritance-20261231.json)
