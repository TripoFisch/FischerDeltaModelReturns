# Which Venice operation changed when freshwater arrived?

Registered 27 December 2026 UTC on d69ad29fce422a1f01d8dda2f08b080d84a97fee.
The [joint intervention](paired.json) added a Chioggia closure on
20 December during warm-up. Preserve that failure. Investigate whether
it matches a real lagoon operation or an instability near the model's
threshold. Do not alter the barrier rules, move thresholds, suppress
a closure or change the start time to improve this outcome.

Use the identical archived Venice control and routed case from the
[paired replay](paired.md), at every 180-second step including warm-up.
Record transition times, for each gate the exact upstream and
downstream levels and trigger inputs immediately before the decision,
and its configured threshold and time held. Require the event logs to
reproduce both original traces. Distinguish an earlier or later move
from a different operation count. Separate closures before and after
the comparison start. Count repeated closures within a single high
tide as separate actions. Check for short reopening and closing cycles
within one hour without inferring their cause from counts alone.

Look for dated public operations from the MOSE operator or responsible
public agency for 20 December 2026, with opening, closing and affected
inlets. Report the exact availability. No record found cannot establish
an open gate. Do not compare a civil alert or predicted high tide as
though it were an actual operation. No automatic acceptance based on a
warm-up exclusion or minor level change. Retain the Venice control
pending independent evidence for any change in operations. Protect
future holds, station checks and prior forecast vintages.
