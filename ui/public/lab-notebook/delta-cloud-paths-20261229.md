# Can the tide carry a salinity discrepancy as a marked moving water parcel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-paths-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Time-ordered water transfers give a smaller and more consistent improvement than broadcasting each gauge error across the network.

## Question

Harmonic weights average transport over a day. They cannot tell which part of the tide moves the water.

## Method

Use the chronological five-minute transfers for the last 25 hours. Track separate salt increments and influence fractions, refreshing observations at eligible sample cells only. Test a hard replacement and finite response over one hour and one half tide. Compare instantaneous, robust tide mean and bounded local multiplicative residuals. Repeat the modeled water cycle without further field measurements to distinguish weakly connected storage.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Instant replacement gave 412.82 µS/cm but 87 station-window failures. A one-hour response reached 428.82 with 15. At half a lunar tide, 433.93 became 432.89 with no nominal violations, 205 improvements among 233 pairs and 97 wins against holding in 231.

The half-tide result beat DSM2 12 times in 15, with errors of 606.82 versus 616.17 µS/cm. The first five days were 591.82 versus 606.86, also 12 wins. The wider comparison gave 15 wins in 21 and 852.55 versus 859.41.

The two extra marshes moved the wrong way, from 4,030.96 to 4,031.43. Their physical-unit mean is an additional guard even for a favorable ordinary network.

## Physics

Transport in five-minute order limits influence to places the earlier water reached. A 6.21-hour response reduces the imprint of an individual sample.

## Prediction

Small nominal gain across the ordinary network. The two marsh locations still need their own salt supply analysis.

## Decision

Continue with a separate local marsh signal and a median input. Do not promote the original marker alone.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-paths-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-paths-20261229.json)
