# Do the same tides and flows carry salt on the corrected scale?

Registered December 27, 2026 UTC on 2ed46c9b2ff207db2016f5c91cc039b53dd7b121.
[Change only the salt units](conversion.md) in Humboldt Bay, Mississippi–
Atchafalaya and the Bosporus. Compare the earlier source values loaded
as chloride versus the explicit salinity inputs. The two simulations
share hydraulic settings, geometry, forcing and mixing. Do not change
a runoff input or the flow solver in this comparison.

Use the runner's read-only store. Freeze one local set of water levels,
river discharges and configured catchment inputs, as present at capture.
Record retrieval times, ranges and checksums. Exclude driver times after
December 26 2026 at 00 UTC. Use an unscored seven-day spin-up starting
December 17 at 00 UTC, followed by two days through December 26 at
00 UTC. Require the normal driver gap rules. Keep optional inputs under
the current driver rules. Stop if required drivers cannot be recovered.
Never fill a gap with a later model cycle. Do not open verification
series. This test uses historical drivers, without any prediction of
future measurements or claim to reproduce an issued forecast.

## Checks

Require every native reporting time on the public 15-minute grid
during both comparison days. Require finite salinities, no negative
values outside 1e−8 tolerance, and no concentrations above the largest
fixed source by more than 1e−6 in salinity units. Require levels, flows
and areas identical in the paired runs. Since all endmembers in each
network have the same scale factor and no salt-sensitive gate is
configured here, corrected values should be old salinity times
1000 / 1.80655 within 1e−6, including initial water, interior channels
and finite pool concentrations. Verify a daily quality field written
and read through the production file codec to 1e−4. Retain failures.
Require all three networks to pass before recommending a dimensional
repair for publication. Hold all other model choices fixed.

Record channel salinity distributions, pool support and any source
limitations. These tests establish a consistent mapping of assumed
inputs. They do not validate observed salinity, forecasts against
competitors, the relative skill of a held reading, or fishing success.
