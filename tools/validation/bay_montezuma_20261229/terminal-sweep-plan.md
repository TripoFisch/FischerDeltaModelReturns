# Does the withdrawal bypass the terminal mobile volume?

29 December 2026 UTC, after three development dates in
[the substep experiment](tp-fb-early-summary.json). The fully
mixed and finite-residence limits lowered mean error. Neither
improved the registered station on all three dates. Both the
instantaneous demand and reversals vary dramatically. The
[terminal flow inventory](terminal-source-plan.md) shows external
supply at node 151 and frequent modeled withdrawals in the same
interval. Under unmodified complete mixing, a diversion can remove
a simultaneous local supply before it reaches the adjacent cell.
If it instead draws from resident water, the incoming source joins
the cell at the same time. A constant choice need not apply when
local and along-channel contributions change.

## Contrasting hydraulic limits

Use all six historical starts, previous water and resident inventory,
unchanged clock, transfers, observations and issue-time constraints
from the [conservative terminal study](terminal-feedback-plan.md).
Leave every water flux and operating condition intact. For positive
local supply S and nonnegative withdrawal D, the net channel flow
away from node 151 is q = S − D, and the incoming node flow
Q = max(S,D). Audit these identities. Define b as the fraction
of ordinary incoming concentration exchanged with resident water
in the original conservative experiment. Set it by the modeled
flows only. Preserve the external load and correct the first
cell by Q times the difference. No fit, season selector, texture,
time shift, upstream gain or station adjustment is permitted.

1. Net sweep. Exchange with resident water in proportion to
   |q| / Q. Matching local supply and local withdrawal form a
   direct bypass and reduce resident contact. At equal rates the
   original junction applies. At full throughflow sample the cell.
2. Overlap. Use the complementary fraction min(S,D) / Q. If
   advection takes unbalanced water past the sensor and a pump
   instead draws from adjacent mixed water, the coincident exchange
   with a balanced source and sink becomes strongest at equality.
   This reverses which flow conditions imply contact with the cell.

These are opposite limiting hypotheses, neither a measured pressure
law nor a lower and upper bound on real salinity. Include the
ordinary concentration from the unchanged zero control and compare
to the fully resident limit. Preserve any separate
[initialized split](tp-disjoint-check.md). No known flow or stage
series may be overwritten. Verify identity, conservative closure,
nonnegative and bounded concentration and all prior station and
measurement checks. Reject if any of the original 5% lead guards
fail, if the mean fails to improve at either sensor position,
or if fewer than three primary dates improve at either position.
If a physical contender meets those conditions, refine the clock
in a dedicated check before any action. Nothing here authorizes a
release or a swap of any drain labels.
