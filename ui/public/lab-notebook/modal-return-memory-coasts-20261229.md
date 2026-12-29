# Can a residual correction for the Bay survive other tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-memory-coasts-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Treating a recent error as permanent failed badly on the Texas coast. Faster decay limited that damage but gave no consistent gain across surveys.

## Question

Do the launch and time-decay corrections help forecasts on other coastlines too?

## Method

Keep all fitted decay, transient and fixed-background alternatives exactly as in the USGS study. Run them on the 39 opened NOAA deployments at their observed clocks using 25-hour intervals of actual time, not a fixed sample count. Report axial and vector RMS, days 1–5 and day 14, opposing calls and both turn penalties, retaining evidence of all failures.

## Measured

Apply the registered velocity and warning criteria to the Bay and other sites separately in both deployment sets. Require preserved accuracy and timing under leave-one-campaign checks. Retain both weekly and daily losses, survey mask and controls. One group loss is enough to reject an operational claim. Compare with the uncorrected interaction model. Require no error cost in either group in either set at any horizon.

## Results

The fixed mean increased RMS error at STX1801 from 18.60 to 28.54 cm/s and at STX1802 from 19.92 to 35.25. With both mean and shear held, average errors rose by 4.22 cm/s in the later non-Bay group and 0.376 cm/s in the later Bay group.

The separate decay rates improved earlier Bay and non-Bay errors by 0.0251 and 0.0698 cm/s. On the later records those gains reversed to losses of 0.0045 and 0.0157 cm/s respectively.

The fixed mean cost more than 5% on four earlier non-Bay deployments, one later Bay deployment and two later deployments outside the Bay. Limiting memory reduced damage without meeting the transfer requirement.

## Physics

The last block can contain a short pulse. Applying the whole residual to each successive tide can produce a large bias even with the tidal timing unchanged.

## Prediction

The later deployments failed the all-group improvement test. Differences smaller than a hundredth of a centimetre per second have little practical weight here.

## Decision

Reject unqualified transfer of a persistent background. Check directional agreement across prior tidal days.

## Limitations

All 39 historical NOAA deployments are already open from the paired survey and predecessor studies. Use their exact archived input records. The 28-day history is the only input beyond the clock. Require the earlier coverage rules. Never open another held record here. No paired DSM2 velocity at the same depths. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-memory-coasts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-memory-coasts-20261229.json)
