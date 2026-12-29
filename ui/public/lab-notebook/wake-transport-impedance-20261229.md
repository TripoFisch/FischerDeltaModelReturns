# Can a pressure-driven vertical velocity split transfer from the flume to real river channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-impedance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A pressure-wave profile with a single effective viscosity hurt velocity forecasts at all 14 instruments. Allowing slip at the bed helped but still lost at 13 sites.

## Question

The tank response carried information about which layer turns first. How much of the field signal can a one-dimensional pressure wave and eddy viscosity explain?

## Method

Use the prior 14 NOAA instrument windows with measured depths and original placement. Treat each fitted mean harmonic as the constraint on a finite-depth oscillating pressure response. Use mixing coefficient 0.4 H u*/6 with u* based on the 28-day RMS speed and 50 Chezy units, dynamic drag slip as a second boundary choice and the no-slip wall as primary. Preserve the fitted constant vertical difference. As an alternative estimate viscosity within 1/8 to 8 times the physical scale on the earlier samples only. Compare seven harmonic amplitudes measured at each depth independently, the joint shear estimate, and holding the last reading. Also measure an additive correction from an earlier fit of the unexplained vertical component on the same harmonic basis.

## Measured

Verify bed height against metadata. Retain exact timestamps, directions, 90-minute turn penalties, opposition and 14-day scores. Require lower average RMS than both earlier methods, fewer false calls, no loss of hits, no timing loss or >5% regression and no loss versus holding. Check exact preservation of the mean, ranks and closure of the additive fit. No new observations or held-out access.

## Results

Across 47,042 paired readings the mean 14-day velocity error was 14.04 cm/s for seven harmonics, 13.90 for the earlier agreement method and 91.27 for holding. The uniform-viscosity law scored 16.26, the slip alternative 14.33 and a training-only viscosity choice 15.83. Day 14 gave 16.06, 13.51 and 15.66 versus 13.04 for agreement.

The agreement estimate detected 541 of 1,425 opposing readings, with 538 correctly oriented and 727 false alarms. The no-slip calculation had 283 detections, 275 correctly oriented and 714 false alarms. Slip reduced false alarms to 671 but detected only 259.

Every training fit selected the lowest tested viscosity. Adding a fitted residual in the original harmonic space reproduced the original harmonic forecast to numerical precision.

## Physics

The geometry check placed the lowest bin within 5 cm of the recorded offset. Matching that position and the mean leaves much of the measured vertical phase unexplained.

## Prediction

Changing the wall condition or choosing viscosity from earlier measurements failed to recover the previous field result.

## Decision

Reject the standalone profile as a forecast replacement. Preserve both layer directions in future comparisons.

## Limitations

Depth is fixed at its deployment value. Unobserved near-bed and surface water, stratification and side channels can affect the instrument’s apparent split.

Four development instruments plus ten from the last comparison. No true competing forecasts with matched two-layer data. Test only physical transfer. None of these already opened periods can support promotion alone. The harmonic fit is based on earlier measurements with no future drivers.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-impedance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-impedance-20261229.json)
