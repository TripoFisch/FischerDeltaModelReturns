# Do the few fastest exchanges set a clock for the entire Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stiff-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Forcing a purely advective clock brought the fast result back, including its late losses.

## Question

Limited by the stiffest cell, the clock may dictate artificial damping everywhere. A full implicit switch affected several late gauges even where the coefficient never changed.

## Method

Use two bounded alternatives. First enforce the positive exact pair average with the shortest stable global substep count satisfying the release Courant limit including the explicit share. Second allow only a stiff face to use a larger implicit share, using its available substep drainage capacity on both sides. Verify common flux, inventory, boundedness and no gate or volume change. Compare total steps, original and corrected launches and all station losses. Keep a separate timestep accuracy control.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

With the moving initial field, the flux-limited shortest clock took 46,664 updates and gave 430.81 µS/cm. It still had three late vetoes, reaching 8.88% stress. The fixed centered count took 139,397 at 432.51 with no original veto.

The intermediate analytic bound gave 432.31 with zero original vetoes and 97 wins over holding. Its explicit depletion never exceeded the specified limit.

## Physics

Charge each face to both drainage budgets. A locally positive update does not guarantee accurate transport through a tide reversal.

## Prediction

All variants share identical discharge. This test addresses time integration, not uncertainty in density or gate operation.

## Decision

Reject the shortest unrestricted advective clock. Retain the intermediate bound for robustness tests.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stiff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-stiff-20261229.json)
