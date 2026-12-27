# What portion of the Passaic forecast is missing between the gauges?

December 27 UTC at `68beb78f869f153742be27a519d3bf39f9c14b03`. The
[earlier comparison](../green_passaic_20261227/README.md) found a
large flow error at Little Falls, even before the Chatham input
ended. This is a source check, not a retuning of that storm.
Examine the Pompton River, which joins the Passaic, before comparing
any new predictions. Leave the three protected trials alone.

Use government station metadata, regional descriptions and the
[Sturgeon configuration](../../../regions/ny-harbor/region.toml)
to verify the order of the main river and tributaries. Document
the most downstream Pompton gauge with both a USGS discharge record
and a matching published NOAA river forecast upstream of the junction.
Check alternatives in the watershed separately, including the Ramapo,
Pequannock and Wanaque if the main stem lacks forecasts. Avoid nested
contributions. Record station identifiers, drainage areas, units,
forecast field identity and direction. Exclude a flow derived only
from a future measured height or a forecast of the target itself.

Check the [Iowa State archive](https://mesonet.agron.iastate.edu/request/hml.php)
for native 6-hourly forecast discharges. Use the same ten Little Falls
issue times on December 14–23, 2026 as before and also inventory the
first Little Falls issue each UTC day from October 1 to November 30,
2026 for an earlier test separate from the December episode. At each
clock select the latest upstream issue at least six and at most 36
hours earlier. Require contiguous strictly future valid forecast
times relative to that input issuance, finite nonnegative flow
explicitly in kcfs and a bracket around the start, with 48 hours
of upstream forecast remaining. Preserve incomplete and absent records.
Check whether the timing is also supported by archived bulletin times
or an independent receipt. A nominal time alone is weaker evidence.

Require at least six December starts and 30 earlier starts with
eligible Pompton signals for a comparison across both periods. If
only one qualifies, use it only as a diagnostic. If no direct
series qualifies, report the gap and register any alternative
separately. Preserve URLs, units, hashes, timing and support. Do not
use future observations, score new model errors, change production
or select model settings in this study. The existing December
measurements and trials were already seen.
