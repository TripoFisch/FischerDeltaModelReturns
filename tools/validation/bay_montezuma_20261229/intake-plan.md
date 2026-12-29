# Can the intake admit a return tide in winter?

Registered December 29 2026 after the [station comparison](tom-paine-hydraulics-plan.md).
The full November 2 measured difference at TPS minus TPI averaged
+0.005 ft. On October 3 it averaged −0.245 ft. A difference in
averages cannot establish a gate position. Figure 20 of the
[DWR study](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=43)
documents both one-way and bidirectional operations inferred in a
different study period. The original 2026 packages prescribed
a constant open fraction in the inward direction, with the outward
direction closed. Neither data source is a direct gate log.

## Before launch

Use the pressure operator and six starts in the earlier study. Read
public California data only, limited to TPS and TPI sensor 1 during
the corresponding 2026 seven-day warm-ups. Use the same clocks,
CSV/JSON agreement, daylight, missingness and repetition checks.
End the diagnostic 6 hours before issue. This allows for telemetry
delay without assuming any particular availability. These 2026
observations were retrieved later, so the results remain historical
hypotheticals. Never consult the post-launch pressure trace for
a command. Do not adjust a missing or questionable head by hand.
No 2025, private intervals or training. Review the archived model
identity at a point on each side. The nominal downstream node
can be 222 metres from the actual structure.

For the final 72 h ending at this cutoff require 80% common support,
a level range exceeding 0.5 ft at each instrument and direction
on both sides of a 0.02 ft dead zone. Count a direction only when
observed at least 20 times. For return flow to be physically
credible require at least 20 quarter hours with water higher inside
by over 0.02 ft and both readings falling by over 0.01 ft. Require
Spearman rank correlation of first differences over 0.5, a ratio
of inside to outside standard deviations between 0.5 and 1.5 and
mean offset no larger than 0.2 times the outside standard deviation.
Do not declare a gate measured. Check sensitivity to 48 and 120 h,
±0.05 ft relative elevation and a 12 h reporting delay. If support
or two timing tests fail, retain the original configuration for
the date and report why. Report near misses. If no date qualifies,
keep all alternatives purely retrospective sensitivity.

## Fixed alternatives

Use the [unchanged demand driver](tp_demand.py), including the
original two thresholds and actual standing source series. At
forecast start only, permit the existing inlet coefficient in
both directions, leaving all other directions, geometry and control
unchanged. As a second test admit half this coefficient on the
return tide. Include original one-way control and unchanged
identity. Run both November dates as mechanism controls even
if the diagnostic declines to open. If a date qualifies use the
corresponding policy masks across the archived reference dates,
explicitly marking unchanged dates. Never backdate a position
into warm-up. No corrections to data, historical rules, levels,
roughness or tracer before or after running.

Require no withdrawal or conservation failure and no response before
first use. Compare stage at all three instruments, relative changes
across the barrier, EC and flow using full, first five days and second
week and the seven forecast masks from the [earlier guard](discovery-entrance-plan.md).
Compare the nominal 194 endpoint to the upstream sensor, and 183
upstream end to the downstream sensor. Preserve alternate evaluation
at the projected TPI chainage. The geometric distances may make even
a large improvement inconclusive. Require pressure and conductivity
improvement on both November controls and on the mean over supported
cases, no >5% station loss, no fewer persistence or competitor wins,
more than one admissible start and independent position evidence before
any field recommendation. Never modify released settings based on
inferred operating history.
