# How far does the tide travel in the Eastern Scheldt?

The existing network took more than two hours to carry the main lunar tide from Stavenisse to Marollegat. Gauges showed about eleven minutes. A 2019 bed survey shows several paths around the banks. In the old channel network the water reaching the east went down one long branch with twelve copies of one cross section. Placing each station on a different branch and letting flats flood and drain made the tide arrive much closer to the observed time.

**Development result.** A two-dimensional replay reduced the average water-level error at the three interior gauges from **54.20 to 11.17 cm** during ordinary tides and **49.14 to 31.36 cm** during Storm Pia. Its input includes the measured outside water level throughout both tests. These are retrospective propagation tests. They cannot establish forecasting performance.

**Independent test.** We froze the 200 m moving-shoreline model with the revised physical opening, the existing discharge multiplier and the original closure trigger. Neither reserved interval had a usable set of real readings from all three interior stations. Both remain unsupported. A separate [branched-channel experiment](../bay_scheldt_20261229/README.md) covers two other intervals.

## What did we learn?

| Question | Evidence |
|---|---|
| What is actually in the installed model? | [Hydraulic and survey audit](mapping.md), [terrain map](terrain.png), [input chain](geometry-audit.json) |
| Do the two gauges have to be in series? | [Pathway comparisons](pathways.md), [assigned water areas](routes.png), [construction and decision rules](routes.md) |
| Does opening the barrier fix transmission through the basin? | [Single-frequency tide and effective area](tides.md), [survey test](wave-design.md), [failed check and correction](wave-correction.md) |
| Can we put real water on the flats? | [Wet and dry storage comparison](surface.md), [equations](littoral.md), [iteration check](iteration-check.json) |
| Does storm timing matter? | [Storm Pia and the earlier warning](pia.md), [operation assumptions](notification.md) |
| Can the result be relied on in a new period? | [Prior selection rules](fresh.md), [single selection](selected.json), [reserved evidence](validation-summary.json) |
| Can the experiments be repeated? | [Reproduction guide](reproduce.md), [source records](sources.json), [calculations checked](checks.txt), [full paired index](pairing.json) |

## Which test was independent?

We issued eight bounded Rijkswaterstaat requests without examining the returned heights. We ranked candidates using only the known historical examples. The [pre-reveal manifest](validation.sha256) contains 317 source, registration, receipt and development identities. The selected surface treatment passed the half-step and finer-mesh water-level checks. After the decision was fixed, one [validator](validation.py) opened the two previously unseen periods. Each design allowed 48 hours of initialization before a fourteen-day test, and required at least 90% native pairs including the 00 subset.

| Interval, UTC | Marollegat | Other stations | Outcome |
|---|---|---|---|
| 1–17 February 2022 | All 2,305 records marked 25 | Outside and inside Roompot complete, Stavenisse had three 25 records | Zero strict pairs at Marollegat |
| 1–17 September 2021 | All 2,305 records marked 99 | Outside and inside Roompot complete, Stavenisse had two 25 records | No numeric Marollegat target admitted |

[Rijkswaterstaat describes code 25 as interpolated and 99 as a gap](https://rijkswaterstaatdata.nl/projecten/waterwebservices-overschakeling/). Its validation status is a separate field. The [eight receipts](reserved.json), [qualifier audit](qualifiers.json) and [original outcomes](validation-summary.json) preserve each failure. We kept these dates in the decision, without treating estimates as real gauge readings or dropping the difficult station. The planned scores at three sites cannot be computed.

## Decision

Keep the new pathways and finite storage as research candidates. Preserve the running model. The reconstructed early-warning cases benefited in one storm but were sensitive to network geometry. The highest interior face speed almost doubled when cells were halved on the ordinary replay, even as water-level errors remained similar. Further tidal checks, current and bed diagnostics, survey validation and operational records are needed before using these results for forecasting or tracer transport.

## Registered questions

[Hydraulic inventory](zeeland-gaps-plan.md) · [Bed survey](zeeland-terrain-plan.md) · [Original route](zeeland-axis-plan.md) · [Branches](zeeland-fork-plan.md) · [Storage on flats](zeeland-flats-plan.md) · [Numerical refinement](zeeland-resolution-plan.md) · [Harmonic waves](zeeland-wave-plan.md) · [Effective area](zeeland-effective-plan.md) · [Two-dimensional replay](zeeland-surface-plan.md) · [Wetting and drying](zeeland-wet-plan.md) · [Pia timing](zeeland-notice-plan.md) · [Independent periods](zeeland-fresh-plan.md)
