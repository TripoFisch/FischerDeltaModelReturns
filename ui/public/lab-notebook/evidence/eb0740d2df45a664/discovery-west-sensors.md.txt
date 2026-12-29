# The two exterior water levels are still not both measured

The [Iowa State Environmental Mesonet California DCP station
table](https://mesonet.agron.iastate.edu/sites/networks.php?network=CA_DCP&station=APC)
contains 4,282 mapped rows in the [dated receipt](discovery-west-locations.json).
All had usable coordinates. Six fall within 6 km of either the mapped
west entrance or model node 198. None falls within the registered
500 m radius. DBIC1, the closest at 1.56 km, is the same DWR
station as DBI near the eastern entrance. DBDC1 measures the interior.
BXRC1 and EACC1 at Bixler and Discovery Bay are also too far away.
The other two stream gauges are on Old River.

Two California Water Board CEDEN water quality locations looked
plausible by name. The [Lighthouse Point location](https://waterqualitydata-rtp-vip.epa.gov/provider/STORET/CEDEN/CEDEN-544CCC007/)
on Indian Slough is at 37.9182 N, 121.5850 W, well east of the
western position at 37.91743 N, 121.60447 W. The
[Newport Drive location](https://waterqualitydata-wjc-vip.epa.gov/provider/STORET/CEDEN/CEDEN-544CCC014/)
is at 37.8944 N, 121.6180 W, on Kellogg Creek to the south.
Neither location qualifies for an exterior head constraint.
No western stage or discharge observations were obtained. This
limited search does not exclude a local logger or a separate district
archive. Record coordinates here refer to monitoring locations,
not surveyed probe positions.

The branch comparison therefore imposes an estimated western tide
by adding an unshifted model gradient to measured DBI. The estimated
difference is internal to each complete hydraulic simulation and
may carry the very errors being tested. Cases with different
simulated gradients are sensitivity controls only.
