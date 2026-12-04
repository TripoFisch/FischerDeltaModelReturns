# Quality program: implemented changes and experimental decisions

This increment addresses the December 3, 2026 audit. It repairs confirmed
defects, makes fair comparisons repeatable and tests proposed improvements
against actual archived inputs and observations. It does **not** establish
general fourteen-day forecast skill.

The [December 4 follow-up](quality-followup-20261204.md) adds the first
soil-storage transfer comparison, local Freeport diagnosis, full-mass tracer
curves, salinity increment attribution and frozen forecast competitors. It
records improvements alongside the gates that still fail.

The follow-up [river operations and own-solver validation](river-forecast-validation.md)
tests the April release event and repeats the November initialization experiment
on our expanded hydraulics. It also makes incomplete ensemble support explicit.

The next [covered river budgets and three salinity events](river-budget-and-salinity-events.md)
ran on the new compute server. It finds conditional initialization gains in
all three windows, but rejects promoting the historical tributary-delay proxy:
Verona improves while the Freeport release pulse worsens.

| Workstream | Implemented and tested | Decision |
|---|---|---|
| Rain and gauges | Missing-value screening, exact-date repair, configured measured-gauge fetching, forecast and initialization coverage | Adopt the repairs |
| Bay currents | Correct shore-face assignment, physical residual forcing, boundary flux recovery, wet connectivity | Adopt the correction; independently measured current accuracy remains to be established |
| Permanent contest | Nightly matched observations/source/baselines, activation receipts, exact variant issues, native source horizons, preserved calibrations and failed-build history | Collect prospective evidence without relabelling older archives |
| River spill passage | Actual browser engine on changing fields, complete outgoing mass-time curve, conservation and censoring, leading forecast-gap repair | Adopt the diagnostic and routing repair; no invented bend/storage multiplier |
| Ensembles and initialization | Archived coherent HEFS river traces, CRPS/coverage/Brier scores, paired free/initialized transport forecast | Keep experiments separate from the default forecast until broader verification |
| Environmental inputs | Optional MRMS ingestion and measured runoff ablations; soil/snow/water/thermal satellite availability review | Do not promote an input merely because it is more detailed |

## Confirmed physical and input repairs

The rain adapter can replace the observed −254,000 mm sentinel on exact
affected days while retaining valid zeros and valid existing values. Actual
provider tests repaired 22 areas on two archived dates. Dry Creek's configured
USGS gauge now enters the normal fetch plan. Missing gauge intervals fall back
to the estimate rather than becoming measured zero. Missing rain is counted
separately during the ten-day runoff initialization and forecast window.

The Bay crossing search had selected opposed banks around a bend. Its old
correction also amplified potential forcing to compensate for boundary flux
lost during interpolation. At the November 26 peak, a 24.865 m/s published
current became 0.461 m/s; three actual engine particle probes fell from
19.416–23.101 to 0.347–0.391 m/s. The correction retains all 25 crossing budgets.
The maximum encoded mismatch was 1.8105 m³/s on a 5,287.131 m³/s target.
[Reproduction and limits](bay-crossings.md).

## What the new experiments say

**River passage.** A 1,000 kg conservative plane-source pulse below Keswick
on the December 3 published fields reached the Delta boundary at a median
5.50 days and p95 of 5.84 days. All mass arrived; three time-step/seed cases
closed their mass budgets. The full first-arrival, peak and late-tail data are
retained, not reduced to one travel time. This checks computation on supplied
hydraulics, not agreement with a real tracer spill. Independent cross sections,
operations and tracer curves are still needed before adding Sacramento storage
or curvature-dependent mixing. [River benchmark](../../tools/validation/river_hydrograph/README.md).

**River uncertainty.** The November 19 HEFS archive supplies 44 coherent traces.
Three Upper Sacramento gauges reach nominal hour336; the Lower Sacramento
archive stops at hour264. After routing and edge support checks, the coupled
handoff reaches hour252. At nominal day14, raw Upper HEFS beats persistence
in CRPS at Bend Bridge and Colusa, and loses at Wilkins Slough. Its intervals
are broad. Routing with a 24-hour initial offset barely changes the scores.
This is flow uncertainty conditional on common weather, **not** a jointly
coupled river/weather ensemble. [Archive replay and scores](../../tools/validation/hefs_sacramento/README.md).

**Salinity initialization.** With 34 usable analysis gauges, seven of eight
withheld stations improved in daily-mean MAE over a 332-hour archived forecast.
Mean relative error improved 49–62% in the first two days, declining to 4.5%
in the final partial day14. Port Chicago did not improve. The analysis was
conditional on DSM2 forecast hydraulics. The subsequent paired test on our
expanded hydraulics improved seven of eight held-out station MAEs, with
56.8% relative-error reduction on day1 and 4.4% on the final 20-hour bin.
Both real floodplain blocks stayed dry; active flooding and independent origins
remain untested. [Initialization experiment](../../tools/validation/assimilation/README.md).

**Radar and satellites.** Two wet-period tests used 216 archived MRMS hours.
Hourly radar raised runoff RMSE in both periods (63.15→67.26 and 3.08→4.59
m³/s); the first period had only 75/120 observed hours. The curve-number
runoff model needs attention before higher-resolution rain can be assumed to
help. SMAP, SNODAS, OPERA and ECOSTRESS were checked for actual availability,
latency and plausible physical use. No unvalidated soil-wetness conversion
was enabled. [Measured ablations and source assessment](rain-input-ablation.md).

## Next scientific gates

1. Accumulate actual activation receipts and identical-issue model comparisons,
   across several storms and quiet periods. Older ledger timestamps are not
   proof of public availability; observations also lack historical revisions.
2. Validate full river arrival curves and diversion budgets on independent
   events. Improve operations and active-channel geometry where observations
   identify the error before fitting additional mixing or storage parameters.
3. Obtain a defensible joint identity for meteorological and river members and
   complete lower-river boundary support through day14. Arbitrarily pairing
   historical HEFS trace years with weather member numbers is not coherence.
4. Extend the completed own-solver initialization test to multiple archived
   forecast origins and active floodplain exchange, with input latency and
   withheld stations enforced.
5. Promote radar, soil, snow, inundation or thermal inputs only after matched
   ablations show material gains in the affected physical process.

The replay commands and tests are committed so these gates are repeatable.
Experimental adapters and initialization are not enabled by this change.
