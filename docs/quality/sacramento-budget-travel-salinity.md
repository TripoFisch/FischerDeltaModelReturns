# Sacramento budgets, independent timing, and exact land exchange

December 4, 2026. Three agents and the Bay compute server continued the
[interface/restart tranche](interface-restart-river-results.md). This batch adds
measured boundaries, independently selected river tests and a discrete
channel–land exchange repair. The upper water budget is **partly explained,
not closed**. Two independent lower-river pulses now have usable timing checks.
The salinity correction is physically warranted but does not materially improve
observed EC in these replays. Experimental routing remains unpromoted.

![Matched budget and timing comparisons](sacramento-budget-timing-20261204.png)

## Upper Sacramento: measured water before fitted corrections

Butte Slough near Meridian provides an additional measured upstream boundary
when the control volume includes the Sutter conveyance system. It is not an
outlet gauge, and this ledger does not assume immediate arrival at Verona.
Its addition changes the November 20–December 1 upper residual from
**−87.69 to −69.54 m³/s** on the same 246 covered hours: a **20.7% reduction**.
The remaining covered deficit is **61.59 million m³**. No residual-derived
inflow was fitted.

The existing mainstem storage estimates can be combined only where their
interval masks exactly match the enlarged ledger. All original width cases
remain; the median case illustrates the result below.

| Window | Previous boundaries | Add Butte Slough | Then measured-stage mainstem storage |
|---|---:|---:|---:|
| April initialization | −35.11 | −22.67 | −12.38 |
| April release pulse | +8.65 | +21.96 | +0.87 |
| April storm | −56.12 | −36.55 | −44.40 |
| Full November | −78.16 | −60.79 | −53.93 |

Values are upper-volume residuals in m³/s on identical covered intervals within
each row. These are accounting diagnostics, not forecast errors. Butte Slough
alone worsens the pulse balance; adding observed mainstem storage makes that
particular balance much smaller. Storage worsens the storm residual. The
full-November window differs from the shorter transfer window above; the latter
has no prior exact-mask storage result, so none is invented. Mainstem width
sensitivities do not represent surveyed Sutter/floodplain storage or confidence
bounds.

The source audit narrowed the unresolved terms:

- **Tisdale:** no valid discharge was retrieved for these windows, and November
  head/gate observations are missing. Rehabilitation and monitoring changes
  invalidate an assumed reliable zero. Design documents describe a controlled,
  potentially reversing connection; an open fish-passage notch does not
  automatically supply persistent eastward throughflow.
- **Sutter:** stage declines make storage release plausible, but point stages,
  gaps and different datums do not determine a distributed storage volume.
  Pumping capacities are not operating histories; paired irrigation withdrawals
  and returns must be counted together.
- **Natomas Cross Canal:** it is a real missing upper-volume basin. Historical
  hydraulic studies estimated some boundaries from Verona itself, which would
  invalidate independent verification here. The remaining deficit's runoff-depth
  equivalent is only a scale diagnostic, not an estimate of runoff.

The [source audit and complete budget results](../../tools/validation/river_budget_attribution/README.md)
retain station identities, obsolete ratings, design revisions, all five windows,
stage/edge sensitivities and conditional physical constraints.

## Independent timing: a useful result, without a universal winner

Dates were selected before candidate scoring from calendar strata, upstream
pulse shape and observation availability. May–October supplied three non-pulse
controls. A separately declared winter cohort supplied two complete 14-day
Verona–Freeport pulses, beginning **January 4 and February 21**. Both old and new
section fits exclude measurements on or after January 1, 2026. A March control
overlaps February and is not another independent event.

| Local Verona–Freeport comparison | January | February |
|---|---:|---:|
| Apparent observed crest lag | 7 h | 8 h |
| Old central / new storage crest error | +4 / −1 h | −1 / −5 h |
| Old zero anchored flow RMSE | 94.06 | 66.84 |
| Old central absolute flow RMSE | 71.13 | 65.64 |
| New translation absolute flow RMSE | 69.61 | 65.92 |
| New storage absolute flow RMSE | 69.06 | 65.39 |

Flow RMSE is m³/s on common native samples. Positive timing error means late.
Timing uses a retrospective 24/24/25-hour tidal filter with complete support;
it is flood-wave timing, not tagged water, spill arrival or pollutant dispersion.
American River inflow can change which crest appears downstream.

Much of the apparent winter improvement comes from removing a constant
pre-origin offset. Storage contributes only **0.55 and 0.52 m³/s** beyond the new
translation on these two native comparisons. The new timing helps January and
hurts February. Removing the offset also hurts some seasonal controls; the
March control regresses against the old absolute route. Therefore neither a
universal faster delay nor a universal offset-removal rule is justified.

A further Wilkins-selected search excluded all already-scored windows.
Of **228 candidate origins**, 108 remained after overlap exclusions; none
passed the frozen closed-pulse and complete-source criteria. Feather/Verona
gaps prevent claiming independent upper-reach travel-time validation from that
search. This is a limit of the examined cohort, not proof that no usable event
exists elsewhere. Earlier through-route scores remain diagnostic and often
have much less support.

[All 288 matched score rows](../../tools/validation/river_independent/RESULTS.md)
and the [upper selection audit](../../tools/validation/river_independent/UPPER_SELECTION.md)
are retained. No coefficients were tuned to these outcomes.

## Salinity: retain the physical fix; attack larger errors next

Previously, land credited withdrawals at the prior record's node concentration
while the channel solver removed the current substep mixture. Netting opposite
flows and assuming port direction from its name also lost transfers. The repair
uses the actual concentration integral and each port's signed flow at its real
attachment node, limits total returns against the same soil inventory, and
reports combined exterior and internal ledgers. Restart version 2 prevents
mixing exchange conventions. Channel-only EC-to-kappa conversion now explicitly
rejects attached stateful land, avoiding inconsistent constituent inventories.

Four serial August–December transports used identical archived DSM2 HYDRO
water, source inputs, geometry and fixed soil parameters. The current legacy
mode reproduced the prior code exactly in all **13 saved trajectory/state
fields**. Across weekly segments, the largest land/channel transfer mismatch
fell from **19.58 million to 0.001354 EC·m³**, the latter consistent with
accumulation roundoff. The largest combined residual normalized by gross
inventory/throughput fell from **2.08e−7 to 2.65e−9**; the pre-existing channel
numerical residual remains visible.

That is numerical consistency, **not a measurable forecast win**. Across four
reused 14-day windows and eight fixed stations, daily MAE worsened by less than
**0.0003 µS/cm** in each aggregate event; existing errors are roughly
517–826 µS/cm. There were 195 improved and 251 worsened accepted station-days,
all by very small amounts for this isolated repair. The broader soil-store
versus prescribed-drain comparison is different and has its own local harms.

The [salinity results and full receipt](../../tools/validation/salinity_exchange/RESULTS.md)
preserve all station/day comparisons, masks, parity gates and units.
These runs use our transport on archived hydraulics, fixed soil-water storage
and EC-volume proxies. They do not establish physical salt mass, independent
soil chemistry, our own hydraulic skill, or an external-model victory.

## Verification and next scientific decisions

Compute verification passed **1,444 Python tests**, with nine explicit optional
reader-dependency skips and one deselection. The pushed branch's full CI runs
the project's test extras separately. The independent audit recomputed all
288 river scores and filters, verified 42 river source files, and recomputed
128 salinity station/branch score rows, daily support and aggregates. Runtime
package hashes, input hashes, plans, traces and gates are archived. All jobs
used one research CPU with at most 8 GiB; weather collection stayed enabled.
The normal worker was restored. Existing UI controls and production routing
settings were preserved; no outside messages were sent.

The next work should follow the size of the remaining errors:

1. Build an independently forced Sutter/Natomas water budget: actual areal
   rainfall and antecedent storage, withdrawals/returns, Tisdale operating/head
   evidence and distributed storage geometry. Do not derive missing inflow from
   the Verona target.
2. Recover independently verifiable upper-reach forcing and complete event
   support before judging wave timing or prescribing a faster delay. Separate
   discharge waves from water residence time and spill tails.
3. Diagnose salinity boundary chemistry, initial inventory and spatial/tidal
   transport errors. The exact exchange repair is retained, but its negligible
   observed effect shows it is not the dominant source of current EC error.

No new fourteen-day forecast skill or whole-system superiority is claimed.
