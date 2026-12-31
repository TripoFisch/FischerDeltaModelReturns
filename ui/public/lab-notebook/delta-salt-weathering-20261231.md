# How long should recent salt variability affect the forecast range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-weathering-20261231.html) · Forecast verification · 2026-12-31 · completed

Capping the range improved the average two-week result at 21 of 23 conductivity stations and both salinity stations. It still missed too often on the newest one-day conductivity forecasts and on day fourteen for salinity.

## Question

Can short-lived changes in salt fluctuations explain the overconfidence of the previous day-ahead ranges without widening the entire second week?

## Method

Repeat the registered delta-salt-bands-20261231 intervals and require the same interval file digest first. Preserve every original prediction and interval target. Use hour medians after removing the same fitted tide. Compare the root mean square of adjacent changes in the most recent 50 hours with the value over the full available history. Require at least 25 differences in these recent two tidal days. For gaps and a zero denominator use a neutral ratio. Let the ratio relax exponentially to one with a 50-hour time scale. Apply that factor to the previous tidal residual width.

As a second approach, cap this adapted half width at the older static width. As a third approach let the range tend toward the historical width with an equal mix when the lead matches the observed persistence time. Estimate that time as the first positive whole-hour lag where differences of the tidal residual have a mean square at least as large as the variance of those hourly values. Require 100 pairs per lag, use the longest supported lag if no crossing occurs and never use an outcome to estimate the persistence time.

Compare against both prior controls using the same coverage, widths, score, weights and missing counts as before. Require mean coverage from 85% through 95% under both weights on all five windows and lower interval scores than the static range and the previous residual range at a majority of sites on each. Keep conductivity and salinity separate. Record unsuccessful alternatives. Do not adjust constants or promote a method from these already examined starts.

## Measured

Coverage, omitted pairs, mean width, mean interval score, duration and recent scale of historical changes.

## Results

Reproduced the earlier width digest, all 2,550 earlier station comparisons and the complete 56,418 matched historical forecast pairs. The median time scale was 107 hours across 726 conductivity starts and 3 hours across 64 salinity starts.

For the full period, the capped interval covered 93.4% of conductivity observations averaged across sites. Average width was 662 µS/cm compared with 758 µS/cm before the adjustment. Both salinity sites improved their scores and mean coverage was 94.8%.

In the later one-day starts, the capped estimate covered only 79.9% for conductivity. Even the gradual return to the historical range reached only 84.0%. On day fourteen the cap covered just 79.5% of salinity readings.

Of ten checks on conductivity, the local rule passed one, the capped rule three and the gradual return none. For salinity they passed zero, two and two. On day one conductivity, changing the weight of repeated observations changed the verdict for two rules.

## Physics

Recent fluctuations can indicate changing salt supply or mixing. A short-lived correction allows that evidence to fade. The estimated duration also depends on the tide fit and sampling and cannot identify the cause.

## Prediction

A useful rule must improve the interval score against both previous ranges at most stations while covering close to 90% of observations at both short and long leads.

## Decision

Keep these ranges experimental. The average hides undercoverage at specific leads. Investigate why observations so often fall below the one-day prediction before changing the interval width again.

## Limitations

These dates already demonstrated a reversal of error at the end of December. No independent generalization claim is possible. A sensor problem or a quiet period can also change the apparent amplitude of short-term variations.

## Reproduction

Rebuild the first group of intervals, then follow README.md. Each rule must reproduce the earlier missing counts and interval scores before examining the new results.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep these ranges experimental. The average hides undercoverage at specific leads. Investigate why observations so often fall below the one-day prediction before changing the interval width again.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-weathering-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-weathering-20261231.json)
