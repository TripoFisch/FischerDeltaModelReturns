# Do the large baseline salinity gains in the Delta survive a new start?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-external-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Large gains from unrestricted spatial updates repeat in September, as do their failures. Tracking slower updates along the water paths is more stable.

## Question

The geometry and prior-flow restart candidates have strong averages with known localized failures.

## Method

Using the same new start, repeat anchored median, unbounded flux, short, capshort and the 25-hour forward and reverse parcel hypotheses. On this date require every normal guard, including the western stations. Retain disqualification from earlier failures. Report any gain in observations at which persistence wins against the original baseline.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The median spatial estimate cuts the ordinary mean from 493.88 to 391.53 µS/cm and beats holding at 18 rather than 11 of 42. The undamped flow version averages 395.86 with 17 such wins. They cause 54 and 44 ordinary station-interval failures. On days six to ten at Bacon Island the first method raises 29.66 to 67.78.

The short and fractionally bounded short versions average 476.45 and 477.81, with four and three failures. Rapid chronological and backward updates average 446.74 and 449.76 with 22 and 18 failures. Neither eliminates the large losses with shifted targets.

Half-tide contact in the forward and backward directions gives 491.66 and 491.72. Both keep the eleven wins over persistence and stay within 2.4% added error under target stress. Both still need launch-input sensitivity checks.

## Physics

The freshwater end remains vulnerable to observations from other branches. Time ordering and gradual uptake prevent some abrupt substitutions.

## Prediction

The calendar change confirms that the largest mean gains are physically unsafe to generalize under the stated tests.

## Decision

Reject the large updates and carry only the low-influence variants forward for stress tests.

## Limitations

The test uses one additional historical launch. Scores are station RMS errors in µS/cm. Future external conditions are reconstructed. There is no prospective forecast, unobserved year or direct DSM2 QUAL match on this date.

The September 18 verification interval is separate from the original six scored intervals. Published earlier model results exist. Its initialization overlaps the September 3 verification period. This tests transfer to a different launch. It is neither a prospective test nor a new independent validation year. All other holdouts remain closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-external-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-external-20261229.json)
