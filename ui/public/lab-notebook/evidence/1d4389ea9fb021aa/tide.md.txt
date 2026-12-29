# Does an incoming tide improve estimates at missing gauges?

There is some evidence of an arrival-time effect. Across the five meters, accounting for an incoming wave reduced velocity errors. The gains were smaller and sometimes reversed where a valid measurement was available on each side of the missing gauge. Using these speeds in a volume projection helped the dye but did not beat the simpler current estimates.

The [third protocol](prior.md) used local hydraulic depth and a drag estimate from the independent Renton section. The river discharge controls the nominal steady component. The calculation uses later and earlier observations and cannot be used as an issued forecast. For all omitted-meter hydraulic comparisons, replacing the withheld data with an impossible constant left the reconstructed flows and volumes identical.

## Estimating a current without its meter

The errors below are mean absolute speed differences in m/s. Average first by meter, then across meters. All columns use depth-adjusted velocity. Each meter was excluded from its own estimate. A simultaneous estimate uses the nearest available readings at the same clock time. For the phase alternatives, combine the recorded speeds at the clocks corresponding to the reconstructed wave's arrival. This changes the support around the edges.

|Time offset|All Aug|All Sep|Bracketed Aug|Bracketed Sep|
|---|---:|---:|---:|---:|
|None|0.088|0.152|0.069|0.124|
|1 m/s incoming wave|0.083|0.105|0.063|0.095|
|Gravity wave, no friction|0.085|0.136|0.065|0.110|
|Half drag rate|0.079|0.112|0.065|0.110|
|Full drag rate|0.080|0.116|0.071|0.122|
|Double drag rate|0.087|0.135|0.080|0.131|
|Full rate with attenuation|0.085|0.177|0.115|0.191|

Both dates have five meters for the full record. The narrower test uses only times when every method has measured support on both sides. This leaves three locations in August and two in September. The bracketed September comparison had only 145 interpolated two-minute bins. Those bins are strongly dependent. The 1 m/s test improved the September bracketed error while reducing directional agreement from 94.4% to 91.2%. The full-rate calculation implied median lags from East Marginal to Cherry of 58 minutes in August and 105 in September. See the [August](aug-meters.json) and [September](sep-meters.json) comparisons.

## Incorporating gaps in the water balance

This test uses the same supported current inputs as the [five-section projection](projection.md). It supplies a prior for a missing reading before imposing the change in water volume. Each meter hold removes the complete record before even estimating missing speeds at other sites.

|Gap assumption in depth projection|Aug curve, min|Sep curve, min for seven|Sep curve, min for eight|Held speed Aug, m/s|Held speed Sep, m/s|
|---|---:|---:|---:|---:|---:|
|Broad river inflow|47|26|82|0.128|0.178|
|Same time at neighbors|65|26|23|0.112|0.171|
|Gravity wave|67|26|23|0.111|0.160|
|1 m/s wave|70|31|28|0.109|0.156|
|Full drag rate|70|38|34|0.110|0.163|

The gravity-wave case matched all three August passages and both September arrivals. It recovered the weak September record that the broad prior missed. The result was stable on a 15 m grid. But its first August peak at Cherry was 36 minutes early, the return 52 minutes late and the third peak an hour early. The same method without the projection gave lower omitted-current errors, 0.085 and 0.136 m/s. The full drag rate missed the September return under the projection.

The depth-adjusted sensitivity with a cap and residual factor and gravity wave had 45 minutes of August curve error and 23 minutes in September before adding the marginal rise. It missed that weak signal. Adding its missing-signal penalty raised the September average to 79 minutes. Reducing prior uncertainty in other cases forced implausible speeds. Of 62 configurations across dates, nine failed the hydraulic screens before tracer scoring. No method satisfied all checks. See all [August](aug-wave.json) and [September](sep-wave.json) cases.

Keep the frictional phase calculation available for an independent check at a different site. A pressure wave and transported material have different speeds. Neither phase speed nor a lateral point-speed adjustment should be applied as a correction to the concentration itself.
