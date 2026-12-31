# Can a six-hour forecast clock support a correction to tidal timing?

The earlier sampling test rotated sparse observation clocks across a complete first day. Here the missing information is in the forecast itself. Late Sturgeon conductivity predictions in the ledger are six hours apart, close to half the 12.4206-hour lunar tide. Estimating a delay from those samples could introduce a false tide. Do not create unobserved hours or change the ledger.

The preceding delta-width-transfer-20261231 study mixed a half-hour delay with a storage response using the historical width-to-depth percentile. It improved two early days over the issued model. Uniform storage was nearly as good. Fix the continuous response and the same mapping exclusions for this test. This is a retrospective diagnostic on known sites and an already examined archive. It cannot establish independent skill.

## Freeze the input

Use the paired Delta starts from the December 31 midnight UTC snapshot and require the same 67,679 matching forecast pairs and 420 original station-day comparisons. Use the forecast ledger alone to generate alternatives before checking observations. Work only at target times in each original Sturgeon publication. Take the six-hour model clock, at positive multiples of six hours after nominal issue, after actual publication and within fourteen elapsed days of it. Require 56 distinct points, four per lead day, and an unambiguous physical mapping. Keep other cases unchanged and record their support.

Use the first-day hourly response and separate trailing second-day response from delta-tidal-shape-20261231 at the same forecast times for validation. Hold out the interleaved forecast points from the sparse calculations. A fit may see future target values already supplied by the very same forecast but cannot use a later launch, DSM2 or a gauge observation.

## Three ways to estimate the change

1. Primary trial. Fit a seven-day sliding window of the six-hour clock. Use the nearest full week at the ends. The principal lunar tide and a twelve-hour tide move by roughly half a cycle relative to each other in one week. Resolve the lunar sine and cosine together with nuisance terms for a twelve-hour alternation and a daily sine and cosine. Remove each four-point day's mean from signal and predictors. Change only the lunar component.
2. Pool the whole fortnight using the same projection. This permits almost a full beat cycle but assumes more stationary conditions.
3. When the timing is ambiguous, test smoothing alone. Take the difference from the mean of the adjacent samples divided by one minus the cosine of the lunar phase step, with one neighbor at the two ends. This recovers a pure lunar harmonic at interior points. Apply only the in-phase part of the prescribed response. This method cannot recover the missing direction of a phase shift.

For each arm center changes over the four forecast points in each lead day. If any value would become negative, reduce that day's changes together to the nonnegative limit. Compare on the six-hour clock only. Keep hourly early corrections in a separate joined score. The proposed transformations preserve an arithmetic mean, not salt mass.

## Recoverability before interpretation

At each site compare the estimated change on the first two days against the corresponding hourly change at those same four targets, centered over those four points. Compute the root sum of squared differences divided by the root sum of squared hourly changes. A value below one beats leaving the forecast untouched. No result is possible if the reference change has zero energy. Record sample support and test an unresolved twelve-hour sine on synthetic data. At both sites and on both days require a ratio below one, plus a median ratio below one across supported conductivity stations for each day. Require at least 20 eligible launches at each target.

## Accuracy on the original measurements

Keep every one of the 56,418 paired conductivity and salinity errors. Score days 3 through 14 together, day 14 alone, and the full 14 days including the prior early correction. Show the early-only control and both unaltered models. A late-only difference at a given sample uses that sample's original forecast and reading. Holding steady uses its own confirmed starting readings. Preserve all short days in total error and flag how many have just one measurement.

Require both Grant Line and Rio Vista to improve relative to the issued control and DSM2 on the pooled late targets, on day 14 and over all 14 days. For the pooled late period require a positive benefit against the issued model after leaving out any publication date. On all three windows require a decrease in mean conductivity station error and no loss greater than five percent at any conductivity or salinity site. No result is a reason to promote without independent hourly evidence and conservative transport. If recoverability fails, any numerical accuracy gain is a clue for follow-up only.
