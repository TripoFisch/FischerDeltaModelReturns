# Channel/land exchange: completed historical comparison

The correction removes a real accounting defect. It does **not materially
improve observed EC skill** in these four reused windows. Retain the numerical
fix, while directing the next salinity work toward larger boundary, transport,
geometry and initialization errors. This experiment does not distinguish which
of those larger mechanisms is responsible.

Four serial replays ran on the compute server from the actual QUAL start,
2026-08-04 08:00 UTC, through 2026-12-01 08:00 UTC. Each used the same archived
DSM2 HYDRO water, old geometry, dispersion, sources and zero initial channel EC.
The three soil variants used the same 266 supported fixed-water stores,
initialized from the given drain EC; no land-owned salt sources or assimilation
were applied. This is one transport model with four variants, not a contest
among four independently developed models. These are conditional historical
transport comparisons, not an as-issued 14-day forecast or our own hydraulics.

All declared provenance, parity and physical gates passed. The current legacy
branch exactly reproduced the archived `ad62864` implementation in **all 13
saved fields**, including full station trajectories, final channel/node/pool
arrays, land inventories/counters and transport counters. No coefficient or
case selection followed the scores.

The [complete compact receipt](receipt.json) preserves every scored station-day,
all branch metrics and qualifiers, source-treatment records and the full gates,
with hashes of the original scored artifacts. The separate
[independent audit](independent-audit.json) records the recomputation and source
verification. The station table below includes every local harm.

## What the accounting fix improves

Inventories below are **EC times water volume (uS/cm·m3)**, not kilograms of
salt. Each of the 17 weekly segments separately audits channel, soil and their
combined control volume. Land receipts and returns are measured at each actual
signed port using the same substep mixture as the channel withdrawal.

| Check over the historical replay | Legacy exchange | Corrected exchange |
|---|---:|---:|
| Largest absolute weekly channel/land transfer mismatch | 19,581,780.50 | 0.001354 |
| Largest mismatch / actual gross land transfer | 3.495e-4 | 1.172e-14 |
| Signed sum of interface mismatches | -38,189,109.45 | -0.000572 |
| Largest absolute combined inventory residual | 19,482,639.51 | 347,593.79 |
| Largest normalized combined inventory residual | 2.079e-7 | 2.652e-9 |
| Largest normalized channel inventory residual | 2.668e-9 | 2.668e-9 |
| Largest normalized soil inventory residual | 6.923e-16 | 5.915e-16 |

The combined normalization uses initial channel+land inventory plus absolute
gross exterior throughput and explicit sources/increments, with a floor of 1;
the predeclared tolerance was 1e-6. The old combined residual also fell below
that broad domain-scale tolerance. The new per-interface audit matters: it
exposes a transfer error that the separate ledgers and a generous global
normalization could miss. Corrected combined residuals retain the existing
channel residual; this is not exact-zero conservation of the full replay.

The adversarial synthetic case is a stronger isolated test of the repaired
operation: different attachment nodes, simultaneous opposing ports, reversals,
returns larger than the store, and unrelated exterior sources/sinks. Its old
channel and soil ledgers both closed separately, while combined residual was
183.4786232046. Corrected combined residual was 4.32e-12 and transfer mismatch
was zero. Continuous/split continuation, sources and analysis increments are
also covered by focused tests. These tests demonstrate numerical validity,
not observed hydraulic or chemical accuracy.

## Observed EC results and all harms

Daily MAE is the mean absolute error of matched station-day means, in uS/cm.
Positive changes below mean **worse** error after correcting exchange.

| Reused 14-day window | Legacy soil daily MAE | Corrected soil daily MAE | Change | Prescribed daily MAE | Accepted station-days |
|---|---:|---:|---:|---:|---:|
| Oct 3 | 825.706747 | 825.706812 | +0.000066 | 827.395204 | 112/112 |
| Oct 18, formerly named reserved | 585.337462 | 585.337571 | +0.000109 | 590.359826 | 112/112 |
| Nov 2 | 605.507834 | 605.508002 | +0.000167 | 609.991839 | 112/112 |
| Nov 17 storm | 517.157247 | 517.157538 | +0.000291 | 526.888166 | 110/112 |

Daily relative MAE also worsens minutely in all four cases. Quarter-hour RMSE
improves minutely: changes are -0.000034, -0.000065, -0.000041 and -0.000019
uS/cm in the table's case order. Neither direction represents a material
forecast improvement. The isolated correction is much smaller than the
existing 517–826 uS/cm aggregate daily error.

Every station's change in matched daily MAE is shown here, with no selection
of favorable stations:

| Station | Oct 3 change | Oct 18 change | Nov 2 change | Nov 17 change |
|---|---:|---:|---:|---:|
| Old R at Bacon Island | +0.000009 | +0.000006 | +0.000035 | -0.000147 |
| Middle R at Middle River | +0.000633 | +0.001116 | +0.001214 | +0.001414 |
| San Joaquin R at Prisoners Point | +0.000133 | +0.000370 | +0.000669 | +0.000278 |
| Sacramento R at Port Chicago | -0.000210 | -0.000247 | -0.000237 | -0.000262 |
| Sacramento R at Collinsville | +0.000040 | -0.000090 | +0.000095 | +0.000020 |
| Sacramento R at Emmaton | +0.000111 | +0.000102 | +0.000101 | +0.000033 |
| San Joaquin R at Antioch | -0.000027 | -0.000180 | -0.000309 | +0.000288 |
| San Joaquin R at Jersey Point | -0.000164 | -0.000206 | -0.000229 | +0.000641 |

Of the 446 accepted station-days, 195 improve and 251 worsen. The largest
individual daily increase is 0.001571 uS/cm; the largest decrease is 0.000819.
Port Chicago's corrected station daily MAE remains about 2,164–2,901 uS/cm,
and other stations also retain substantial errors. Improving that coastal/
western-Delta signal requires an attribution experiment; this result alone
does not establish whether the main cause is boundary chemistry, mixing,
geometry, the archived water or initialization.

Soil-store daily MAE is lower than prescribed drainage by 1.688, 5.022, 4.484
and 9.731 uS/cm across those four cases. That is the **different soil-law
contrast**, not the benefit of this flux correction, and is not uniformly
beneficial locally. Prescribed drainage has lower station daily MAE at
Collinsville/Emmaton/Antioch/Jersey Point in Oct 3; Emmaton/Antioch/Jersey Point
in Oct 18; Collinsville/Emmaton/Antioch in Nov 2; and Antioch/Jersey Point in
Nov 17. Prescribed drainage also has slightly lower aggregate quarter-hour
and daily RMSE in Oct 3. This comparison does not authorize a claim that
stateful soil chemistry is calibrated or universally better.

## Support, limitations and reproduction

The same quarter-hour observation/model mask was used for every branch.
Common support was 10,661/10,752 readings (Oct 3), 10,646/10,752 (Oct 18),
10,629/10,752 (Nov 2), and 10,519/10,752 (Nov 17). Daily means required at
least 48 of 96 readings. Bacon Island's Nov 17-window days 3 and 4 had only
40 and 46 readings and were excluded from every daily candidate, while their
available readings remain in quarter-hour scores. No other station-days
were excluded. All station-day harms and counts are retained in the JSON.

Finite nonnegative EC is the screening rule. Latest-revised observations and
approval-status qualifiers do not provide complete measurement-quality flags
or a historical issuance archive. All four windows were previously examined;
the name `reserved_oct18` is historical, not an untouched holdout claim.
There were 659 external ports without a prescribed concentration series, but
their positive inflow volume was zero over this replay. The report still
distinguishes actual branch treatment if modeled return ports reverse.

The root-zone water volume remains fixed. No dynamic rainfall/ET/groundwater
budget, observed initial soil chemistry, full equilibration, flooded-land
geometry, three-dimensional layering or ocean re-entry has been validated.
EC is transported as a linear proxy here; the correction does not resolve
nonlinear EC mixing. A channel-only EC→kappa conversion is now explicitly
rejected for a stateful land checkpoint until its land history, units and
sources can be handled consistently.

Four branch transport integrations consumed 534.8 CPU seconds total on one
CPU, with a reservation of 8 GiB; source reading/hashing/scoring overhead is
additional. This is a single-run resource observation, not a speed benchmark.
There were 83 focused core tests passing with the actual native import on
compute before replay, plus three local scoring tests and independent review
of signs, actual-node transfers, parity, checkpoints and shared support.
The subsequent integrated compute test group passed 1,444 tests, with nine
optional-dependency reader tests skipped and one test deselected. A separate
audit recomputed all 128 station-by-branch score rows, all daily/common masks
and aggregates, exact parity, and 140 runtime-package file hashes; it passed.

Evidence resides under
`/srv/fdmr-compute/research/river-salinity-20261204b/results/salinity-exchange/`:
`declaration.json`, each branch's `complete.json`/`arrays.npz`,
`gates.json`, `matched.npz` and `results.json`. Run signature:
`04543e15b8bc758df062e42153aa50d36c5f8ee66a6de655304bcaa05468e847`.
The gates SHA256 is
`be34ed6a5160a60f1e15ed1fba7a60b7218b99441f68fc5480acd3cf948c1412`;
matched arrays SHA256 is
`59b59ec20158ba39dd6712f6113b3d50ee6466e713d210c5112fdac5f5795c76`.
