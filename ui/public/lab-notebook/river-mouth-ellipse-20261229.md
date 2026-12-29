# Can correcting the phase alone recover the cross-channel timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-ellipse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Correcting the fitted harmonic phase in isolation helped more than correcting amplitude alone, but neither passed.

## Question

Removing a 25-hour mean changes both phase and amplitude. A genuine shift in a measured tide need not mean that the computed tidal strength was wrong.

## Method

Fit the modeled and historical periodic component on all 14 days of each forecast, from the sealed forecasts only. Compare phase transfer at unchanged amplitude, amplitude transfer at unchanged phase, full harmonic vector replacement and residual harmonics alone. Restrict to the diurnal and semidiurnal bands that have a measured frequency. Keep both actual tide directions and the controlled negative phase shift.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Fixed-amplitude phase transfer gave 423.94 µS/cm. At the same reliability scale, changing amplitude alone gave 425.76 and the full vectors 420.96. Their nominal counts of station and lead increases over 5% were two, six and three.

Reversing the direction of the phase adjustment gave 436.10 with 64 local violations. Changing only the residual after projecting out the four components gave 406.81 but 69 violations.

The phase calculation initially unpacked 86 columns as two columns. The scored version splits two blocks of 43 with identical locations and clocks.

## Physics

The decomposition uses complete, already predicted curves with no actual later readings as predictors. Zero harmonic amplitude is regularized in the normalization.

## Prediction

Both the direction control and the high-error residual trial argue against using a single summary to infer the process.

## Decision

Preserve the vector decomposition as a diagnostic, with local failures attached.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-ellipse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-ellipse-20261229.json)
