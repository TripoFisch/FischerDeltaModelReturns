# How local is uncertainty in the terminal return water?

29 December 2026 UTC. Registered after the [paired pilot](tp-pair-pilot-summary.json).
The first three dates favored a common concentration for the equal
drainage flows at 151 and 152. Reversing the labels performed even
better on average. This is alarming. A mistaken inflow, an unlocated
plume and the discretization of nearby withdrawals could all produce
that outcome. Development data suggested the hypothesis. Do not use
positive cases alone to judge the physical explanation.

[An older South Delta investigation](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/sds_srjf/sds/docs/dwr011207.pdf#page=10)
identified return water from different reclamation districts in
the slough. The [reported conductivity range](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/sds_srjf/sds/docs/dwr011207.pdf#page=35)
for agricultural drains was 1,100 to 4,500 µS/cm. The report
does not provide 2026 discharges or constrain the modeled daily EC.
The archive contains a series at each computational node. In August
the four upstream nodes have identical positive flow in every
interval. At 155, the fifth in the chain, that property breaks.
Nothing establishes a shared pipe, a numerical minimum flow or the
claimed position of any individual drainage return in 2026.

## Tests

Preserve each water contribution and the combined imposed EC load
at every water step, including spinup. For a source vector changing
over time apply a conservative map at the time of the input. Do not
resample concentrations or use a fitted observation offset.

* **Shifted control**. Group only nodes 152 and 153 by flow-weighted
  mean. Preserve 151 exactly. If this arm gains just as much as
  regrouping 151 with 152, the apparent signal may not be terminal.
* **Four equal returns**. Group the four upper returns at 151 through
  154, the first block of identical inflows in August. Use the same
  four sources at every date. A common concentration is the limiting
  case of unresolved within-block locations. No pruning by error.
* **Nearest neighbor uncertainty**. Across the entire reach from
  151 through 160, allow one location error in either direction.
  For equal rates, use three equiprobable steps of minus one, zero
  and plus one node. Reflect a jump outside this chain. For unequal
  returns exchange the salt carried by one third of the smaller
  flow in each direction. This preserves each supply and gives
  a nonnegative, bounded mixture. It is a statement of uncertainty,
  not a physical connection between the ditches.

For all arms use the [paired plan](terminal-pair-plan.md), its
source checks, six development starts, warmup, clock, holdings,
supplemental labels and vetoes. Accept only measured positive
modeled return flow for the involved records and require all
unchanged weights to be explicit. Require pointwise conservation
to one part in a trillion, tracer balance within a part per million,
nonnegative concentrations, and unmodified water and step counts.
Test calibration-free improvements over the unchanged baseline,
both plotted locations, all lead windows and station pairs.
If the exact pair alone wins, classify it as sensitive to selection.
A less arbitrary blur must improve the paired average and at least
three ordinary periods, survive the 5% lead veto and match or beat
the total and holding controls. Check all dates including the late
supplement. If there are propagated changes to other stations or
any DSM2 comparison sites, score those separately. The slough
sensor itself has no matched DSM2 challenge. No changes to operational
inputs or promotion without independent returns and gauge locations.
