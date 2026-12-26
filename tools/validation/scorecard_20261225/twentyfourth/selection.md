# Selection on December 5–10

First tested a log adjustment in the existing network assimilation model
with 10 km and 5 km correlation lengths. The 10 km run worsened the 6–24 h
error at Grant Line Canal (130 to 149 µS/cm), Old River near Tracy (67 to
82) and Turner Cut (42 to 45). The shorter length still raised Grant Line
above 137. Neither was selected.

Freeze the following configuration with the implementation in
`fdmr_plugins.transport.salt_restart`. Each station uses the volume mean
of its channel. Pair instantaneous model values interpolated to the preceding
25 hours of observations. Give each populated hour equal weight. Use a
single additive change of 90% of the mean difference, bounded to one third
to three times each initial cell value. At least 18 hours, early and late
coverage, a check on the ratio and a floor of 100 µS/cm protect the restart.
Leave pools, external fluxes and hydraulics unchanged.

The stretches follow contiguous grid channels. At Old River, stop before
West Canal in one direction and the Holland Cut junctions in the other.
At Victoria Canal, include the connected Middle River arm below the barrier.
Taper both changes exponentially along the water with the existing 10 km
correlation length. Use one offset in the short marsh branches between their
confluences, preserving internal gradients. Water then carries the change
freely, including out of the initialized area. These are modeling choices,
not surveyed limits on mixing. The two inputs and the marsh input are
disjoint. Never use the two held-out conductance or salinity records as
drivers.

The unchanged solver has a small signed EC-volume residual even without
initialization. Independently sum net outward water flows at every interior
zero-storage junction times the actual mixed EC time integral. Preserve the
raw residual. Check what this independent calculation leaves unexplained
against the original bound. Compare hashes of all water arrays before and
after each branch.

Use the following exact station list. Length zero means a common increment.

```json
[{"site":"OH4","source":"cdec","channel":90,"length_m":10000,"channels":[84,85,86,88,89,90,91,92,94,95,96,97,101,102,104,105,106,107,108,111]},{"site":"VCU","source":"cdec","channel":229,"length_m":10000,"channels":[135,136,137,138,139,140,141,142,143,144,145,146,226,227,228,229,230,231]},{"site":"381142122015801","source":"usgs","channel":489,"length_m":0,"channels":[460,461,485,488,489,490,491]}]
```

Score December 11–14 and December 20–25 once. Do not use their results to
change the method. Run each region alone too, to isolate any collateral
change. Use the same time schedule for all branches.
