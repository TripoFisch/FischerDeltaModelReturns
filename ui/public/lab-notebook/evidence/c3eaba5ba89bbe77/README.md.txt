# What does a four-to-seven-minute tide shift do to the Delta?

**Hold the change.** The new timing materially changes flow, but two
of the six Sugar Cut discharge windows lacked the required 80% hourly
coverage. The scoring program stopped at its six-start check before
writing any error summary. Ample level and salt data cannot fill those
flow gaps. The next independent test needs additional complete periods.

| Start | Recorded discharge hours | Strong flow comparisons | Opposite signs |
|---|---:|---:|---:|
| 19 August | 217 of 336 | unchanged | 0 |
| 3 September | 141 of 336 | unchanged | 0 |
| 3 October | 277 of 336 | 4,028,711 | 20,041 |
| 18 October | 328 of 336 | 4,010,429 | 44,170 |
| 2 November | 336 of 336 | 4,026,509 | 16,798 |
| 19 November | 301 of 332 | unchanged | 0 |

The two model arms disagreed on flow direction at 0.67% of the
12,065,649 strong section-time samples across the three affected
issues. Both magnitudes had to reach at least 1 m³/s. These are model
differences at the same instants. They do not count separately observed
events. Affected sites can have many adjacent samples and repeated
tidal cycles. The single largest difference reached 1,258 m³/s on
18 October. Gauge coverage was good on each affected date.

Water and tracer checks succeeded on all 24 issue-arm combinations.
Water residuals were below 1.54×10⁻⁷ and absolute conductivity budget
residuals below 4.72×10⁻⁸. Initial salt mass matched and controls were
identical where required. The earlier station masks provide 102
qualifying level pairs and 48 withheld salt pairs. Four qualifying
discharge starts fall short of the required six. Retain the support gate.

## What moved

All three trial methods act only on an unresolved zero lag between
different stations. The primary arm estimates timing from six-hour
changes between earlier levels. A second estimates timing from ordinary
levels. A third requires agreement in direction with both half-window
fits. We kept the original seven-day calibration, 24-hour transition,
15-minute stage and one stored NOAA astronomical query. Missing or
unsupported timing keeps the original boundary. A newly negative
short lag needs the extra known astronomical neighbor. It cannot use a
later observed water level.

| 2026 start | Original lag, minutes | Earlier changes | Ordinary levels | Stable halves |
|---|---:|---:|---:|---:|
| Aug 19 | −8.80 | unchanged | unchanged | unchanged |
| Sep 3 | −8.32 | unchanged | unchanged | unchanged |
| Oct 3 | 0 | −4.19 | −4.46 | −4.46 |
| Oct 18 | 0 | −7.05 | −6.26 | unchanged |
| Nov 2 | 0 | −3.41 | −3.42 | unchanged |
| Nov 19 | −13.71 | unchanged | unchanged | unchanged |

All three affected dates had an archived, coincident extra NOAA tick
with the same value as the astronomical source. Original delivery time
remains a separate test. For preserved negative lags we also preserve
the original end behavior. See the [last-step
study](../delta_tide_tail_20261231/README.md). The [frozen boundary
receipt](boundaries.json) records which inputs changed.

## How to interpret the replay

We use the same historical hydraulic warmup and the same source
operations with, and without, the short-delay correction. Every model
version gets the same initial salt state. The eight withheld sensors
stay out of the initial estimates and no later station measurement
enters the solver. The measured flow at Sugar Cut remains a separate
check in cubic feet per second. Conductivity reflects salt exposure.
Its tracer budget tracks conductivity times water volume.

A shared boundary only has to be routed once. The [routed receipts](routed.json)
preserve the water, flow and transport state hashes and explicit equality
for reused forecasts. The [screen](clock_network_score.py) uses the same stage and flow
targets as the [earlier coverage report](../delta_pressure_network_20261231/gauge-errors.csv)
and the same conductivity targets as the [earlier salt test](../delta_pressure_ec_20261231/quality.json).
Only the timing rule changed. None of these arms includes a pressure correction.

This is a conditional historical diagnostic with previous station and
forcing archives. Only the three affected issue times can expose
the new rule. Earlier experiments had access to some of the same
weather and gauge data, which may include revisions. The 19 November
window is 332 hours. The other five are 336 hours. This attribution does
not compare two solvers and does not establish operational performance.

## Reproduce on the private archives

Use the pinned [timing controls](../delta_tide_endpoint_20261231/README.md),
[network inputs](../delta_pressure_network_20261231/README.md) and
[transport records](../delta_pressure_ec_20261231/README.md).
The paths below use those studies' data stores. Preserve existing
receipts and use new output directories.

1. `python clock_boundary.py BASE FOLDER STORE` freezes all stage inputs.
   Before routing, require the source value and issue hashes from the
   release receipt. Retain the original lock separately when regenerating.
2. Run `python clock_network.py BASE INPUTS STORE CASE` for each of
   `aug19 sep03 oct03 oct18 nov02 nov19`. Each water and transport history
   is reused only for a bitwise identical boundary. Use `seal` as the
   final CASE to bind all output series.
3. Run `python clock_network_score.py BASE INPUTS NETWORK SUGAR PHASE BARRIER ROUTED_SHA`
   with the digest of BASE/route/routed.json. Never open the measured
   targets for this calculation until that routed digest is locked.
   The expected result for the current evidence is a station support
   rejection. No partial score or combined verdict was written.
