# Can a physically finite supply keep the embedded profile from becoming too salty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-supply-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Bounding the vertical range by the local salt supply improved both reversal directions and velocity error in all five supported second fortnights.

## Question

Can we retain the improved velocity and reduce the excessive internal contrast at Van Sickle?

## Method

Continue the coupled linear correction with median pressure and 60-second steps. Compare the open profile to two physical alternatives. Bound the anomaly to the range of the two incoming concentrations while preserving its sum, or apply exponential renewal of each layer by water from its incoming end over half the distance between the stations. Remove the common imported concentration after explicitly balancing incoming and outgoing fluxes, keeping only the anomaly. Test a whole-distance sensitivity.

Compare a bounded upstream history with the instantaneous range limit using a trailing 25-hour minimum and maximum of both adjacent gauges including the present. Keep all gaps and earlier scoring masks. Compare a 24-cell version of the finite renewal and range limits. Preserve axis reversal, homogeneous tracer, bed drag, profile sampling and the previous checks.

Report the RMS error in vertical difference and currents, both direction timings, opposing counts, supports, limits and conservation diagnostics. CM31 has no named upper reference. Compare the magnitude of the simulated difference to availability, without assigning a sensor.

## Measured

A credible transfer must keep the improvement in all three CM24 second halves, avoid worsening both turns at other sites and remain stable with refinement. Keep unsupported chemistry explicit. These are sensitivities after looking at the same windows.

## Results

At Bay Point the 12-cell bound reduced current error from 5.70 to 5.29 cm/s and vertical salt error from 2,821 to 2,321 µS/cm. Flood and ebb errors fell from 9.93 and 6.40 minutes to 8.85 and 5.55. The 24-cell check retained the improvement.

At Van Sickle current error fell from 4.53 to 3.64 cm/s. Summer simulated difference fell from 10,067 to 1,521 µS/cm relative to the open profile. No verified upper height exists there. Correct opposing detections increased from 15 to 38 of 74, with false alarms rising from 2 to 11.

All 522 eligible layer turns were matched. Both partial Toland cases had lower current error but higher vertical error. January salt error rose from 41 to 163 µS/cm.

## Physics

Scaling the anomalies about the same mean controls accumulation without changing total salt. The two end gauges cannot represent every parcel or side-channel source.

## Prediction

Useful conditional improvements survive refinement. False alarms and Toland chemistry prevent a broad validation claim.

## Decision

Keep this bounded method as a candidate for future reach-scale tests only.

## Limitations

The adjacent end members are gauges, not absolute extremal salt bounds. Older and lateral water may come from outside this span. Renewal represents export of anomalies without evolving the section-mean salt budget.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep this bounded method as a candidate for future reach-scale tests only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-supply-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-supply-20261229.json)
