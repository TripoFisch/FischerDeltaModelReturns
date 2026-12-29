# Which hydraulic groups disagree with the international dispersion length?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-partition-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The effective diffusivity and the bank compartment failed in opposite flow regimes.

## Question

A narrower distribution of coefficients can still create large local losses.

## Method

Compare the signed prediction change to the original error using the fixed retained station set. Separate positive and negative mean bias, centered fluctuation changes, size of improvement or loss relative to DSM2, reachable geometry and omission of the worst date. Retain failures. No location-specific coefficient selected.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The variance replacement improved originally high predictions by 38.55 µS/cm on average and worsened low ones by 220.35. The water-proportional store worsened originally high predictions by 159.58 and improved low ones by 24.41.

The variance calculation added approximately 245,462 in squared bias and 159,650 in centered error per pair. The mobile store added approximately 108,082 and 9,615 respectively. Hunter Cut on Nov 19 lost 1,486.72 µS/cm with the variance calculation.

## Physics

Mean retention dominates the compartment error. The variance trial also changes the strength of tides.

## Prediction

The classes are defined by observed residuals for diagnosis only. They cannot be used as selectors at forecast time.

## Decision

Preserve the physical controls and reject a switch based on known future error sign.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-partition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-partition-20261229.json)
