# Follow-up decision · remove fringe storage

The frozen South trial failed. At Middle River the error at 48–119 hours
rose from 19.84 to 26.95 µS/cm and the regression repeated at later starts.
A factorial check on the primary starts isolated the problem. With identical
Old River and Victoria Canal starts, no change to transport gave 18.41,
fringe storage alone 24.22 and the outlet split alone 16.52. Adding the
storage raised the long-term mean from 412.2 to 424.7 against 401.6 observed.
Storage accelerated salt delivery to the river despite preserving the total
inventory. Keep it out.

Freeze the outlet split alone, the exact `bank` diagnostic. Use the same
two starting corrections as before, zero storage and full equal-volume
exchange at a split. No new coefficients, offsets or time cutoffs.
Do not change the marsh candidate or any previous limit.

1. Repeat the [protocol](protocol.md) for the split on the original starts
   and later phases, including all conductivity checks and the independent
   pair. Require no more than 5% increase in long-range Middle River RMSE
   versus current Sturgeon at either start and better short-window range
   and centred error on the primary starts.
2. Test the unused South predictions for December 15–19 at the first and
   last common starts. Use the December 20 water archive. This is an
   additional hindcast including historical forcing, with shorter warm-up.
   These dates were just checked for marsh salinity and nearby Grizzly Bay
   and Hunter Cut. Keep them separate. Require lower pooled South error
   at 6–23 hours than both models, lower centred error and smaller range
   shortfall than current Sturgeon, and no more than 5% long-range harm
   at Middle River against current Sturgeon. Check downstream stations.
3. Require a combined run to preserve both areas' improvements before
   deploying together. Report any deterioration and the last-reading
   comparison. Do not select another split from these results.

The earlier starts remain diagnostic for this decision. The additional
windows share some readings and inputs, so this cannot establish future skill.

```json
{"gap":[1797297300,1797383700,1797470100,1797556500,1797650100],
 "evening":[1797362100,1797448500,1797534900,1797628500,1797707700]}
```
