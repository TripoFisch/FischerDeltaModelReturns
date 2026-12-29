# Can nonoverlap with the initial pulse protect the first two days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-separation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Turning on the correction more gradually reduced early damage without removing it completely.

## Question

All three stressed failures in the tapered oscillation trial came in days one and two. The opening correction and forecast can act on the same anomaly at the same time.

## Method

Keep the observed movement guard, same prior-only weight with quadrupled residual variance and fortnight decay. Turn on the oscillation linearly over one and two lunar days or exponentially over one lunar day. Test a complementary transfer matched to the pulse and a stricter nonoverlap using a full day off followed by a lunar-day ramp. Include the weekly decay and a counterfactual opposite perturbation.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

A linear turn-on over one or two lunar days gave 423.34 and 423.64 µS/cm with 21 of 21 full-period wins on the wider QUAL set. An exponential turn-on gave 423.61. Reversing the correction gave 437.36 and 85 local violations.

The two-day version left one stress outside 5%. On October 18 the simulated delay raised early Sherman Island error by 5.53%. The single-day version reached 5.73% and also missed Mallard by 5.08% under a coherent scale shift.

With all eight reserved meters left at the physical calculation the two-day version gave 428.32 and 15 of 21 paired wins.

## Physics

Pulses and periodic estimates can double count the same information. A smoother overlap is not equivalent to waiting until a full set of tidal observations would have aged out.

## Prediction

The nominal improvement alone would miss this sensitivity.

## Decision

Reject these timings for adoption. Test nonoverlap and direct timing uncertainty.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-separation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-separation-20261229.json)
