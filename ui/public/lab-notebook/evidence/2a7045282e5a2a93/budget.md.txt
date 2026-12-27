# Are we missing an incoming pulse or losing it between the gauges?

27 December UTC at `511ae26e598d03b74908300d948636552164c830`. The [42-hour comparison](protocol.md)
found a high bias in autumn and a low bias in December. The second
branch helped some December targets. Before selecting a new equation,
partition those misses on the exact accepted **six-hour lag** forecasts
from both periods, with six-hour autumn anchor delay. Use every
paired issue and target in the direct sum, keeping dates and controls
fixed. No new forecast, decision about settings, calibration or use of
future measurements in predictions.

At the registered departure time (six hours before each target)
verify the Pine Brook and Pompton Plains forecasts separately against
USGS instantaneous flow at 01381900 and 01388500. Use only the exact
hour. Verify location, code 00060, observation type 00011, ft³/s,
timestamps, source hashes, and approved or provisional values with
no qualifiers. Preserve missing support and flags. Data can be
revised. All these measurements are for error accounting only.
Check September 30–December 2 and December 12–26 inclusive.

For each matched row the downstream signed error equals Pine Brook
forecast error plus Pompton forecast error plus the difference
between the sum of the two measured incoming discharges and the
measured outlet flow at the target. The last term includes travel
timing, missing local inflow, reservoirs, diversions and measurement
errors. It is not a direct observation of routing or withdrawals.
Do not simulate a forecast using these later observations.

Require 90% of matched targets in each period and band, retaining
only events with both upstream observations. Show mean, RMS, signed
10th and 90th percentiles and number of starts and separate times
through 24 hours, hours 25–42 and all 42 hours. Show each term's
share of total squared error as its sum of products with the net
error divided by the sum of squared net errors. Shares may be
negative because errors cancel. Compare also on dates weighted once
by giving each target equal total weight across different issues.

Call an individual term a consistent priority only if it contributes
more than half the squared error and is the largest by RMS in both
periods and both bands under both weightings. Otherwise report mixed
or insufficient evidence. Register any dynamic correction separately.
Do not alter the earlier forecast or award a model win.
