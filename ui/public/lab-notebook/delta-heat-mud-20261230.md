# Can Sturgeon carry heat and fine sediment through its own tidal channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-mud-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Sturgeon carried temperature and fine sediment on its own water in all 553 channels. Both budgets closed after an initialization repair. A replay checks the machinery. It cannot establish forecast accuracy.

## Question

Can a separate heat budget and finite mud bed restore these map fields without importing another solver's predictions or changing water or salt?

## Method

Freeze the issue-time boundary and weather vectors prepared for the run. Drive independent tracers with the operated solver's own interval flows and volumes. Exchange atmospheric heat through the free surface and fine sediment with a finite bed. Keep channels, pools and flooded cells connected. Compare with the unchanged conductivity-only path.

Repeat the rejected temperature trial one interval at a time. The starting file includes flows that are out of balance at junctions before the first solver update. Initialize the two tracer inventories at the first solved volumes, five minutes into the warm-up. Keep the original limit of one part in ten million. Preserve all issue and target times.

## Measured

Compare a known rectangular water column with exponential deposition, current reversal, bed exhaustion, heating and cooling. Pass a uniform tracer through a filling and draining pool. Break a water balance deliberately. Check missing sources, wrong issue, partial layers and a midnight split.

Use archived 19 November 2026 inputs to reconstruct 6,049 hydraulic records at five-minute spacing over 21 days. Inspect 2,017 quarter-hour samples covering 553 channels, ten ordinary pools and 3,099 floodplain cells. The window has 1,328 samples after issue, or 13 days 20 hours.

## Results

Temperature missed the original limit at 1.159 × 10⁻⁷. The first five minutes lost 20,847 °C m³, more than the final net discrepancy of 20,616 °C m³. No later interval missed by more than 19.8 °C m³. Sediment passed narrowly at 9.153 × 10⁻⁸.

Starting both tracer inventories on solved volumes reduced relative residuals to 1.297 × 10⁻⁹ for heat and 1.357 × 10⁻⁹ for sediment. Median channel values after issue were 10.34 °C and 3.87 mg/L. The bed held 23.59 million kg at the end. Two of the 553 channels had no sediment variation after issue.

The tests reproduced the analytic case, rejected the deliberately broken budget, preserved all existing file values across midnight and published either layer on its own.

The combined replay reproduced both channel and pool arrays exactly. Digests of flows, volumes, external flows, channel conductivity, pool conductivity and both floodplain conductivity arrays stayed unchanged. At the first quarter of November 20 UTC, Chromium decoded both fields for 12,000 particles on 492 elements, including 865 particles in pools. Maximum file-to-solver differences were 0.000053 °C and 0.00044 mg/L.

## Physics

The heat and water-plus-bed budgets closed on the operated network, including reversals and open boundaries. The earlier failure shows why the two inventories must start on solved volumes.

## Prediction

Independent skill is unknown. Record issued predictions by lead time and check them against temperature gauges, suspended sediment observations and separately labeled turbidity estimates. Match times and locations before comparing with persistence or another model.

## Decision

Retain both as experimental layers in the local working copy. Withhold a layer if its own forcing or conservation check fails. Leave production and the public scorecard unchanged.

## Limitations

Observations end at 12:00 UTC on November 19, but 16,797 input rows were retrieved later. Weather after the cutoff uses the preceding 25-hour average. This reconstruction includes neither an archived weather forecast nor proof of real-time availability. No held-out observations were opened.

Initial water properties are spatially uniform. The bed starts empty. Surface flux and bed exchange apply only to channels. Pools and flooded areas carry the tracers passively. A single fine fraction cannot represent all sediment classes. No new bed-bound contaminant behavior is implied.

Some sediment inputs use turbidity conversions. Derived estimates need separate labels and uncertainty when comparing with independent direct samples. A closed numerical budget does not show whether a water temperature or sediment concentration is right.

The browser test exercises the real WebAssembly engine and a single replay day with controlled pool sampling. It does not survey every map element. Map rendering precision is distinct from prediction error.

## Reproduction

Use the release and offline input identities in the receipt. With the frozen issue archive and a new scratch folder, run boundaries.py GAUGES SCRATCH, water.py ARCHIVE SCRATCH/network.pickle, then simulate.py SCRATCH LOCAL_HASH temperature and the same command with ssc. Only read a trusted cache created by water.py in this run. The command prints its hash.

For the original start add raw to either invocation. Temperature should fail. Add trace instead to reproduce the interval audit. Use integrated.py ARCHIVE SCRATCH to rerun the solver, then browser.py SCRATCH with the compiled viewer engine, Playwright and SHELL_BIN set to Chromium. The local archive is required for an exact numerical replay. The standalone tests need no archived station data.

## Record history

- 2026-12-30 · Registered the mechanism, control, measurement scope and rejection rules before testing.
- 2026-12-30 · Recorded the failed initialization and specified the first solved state before repeating the budget tests. Retained the original criterion.
- 2026-12-30 · Repeated the run with the 2.1.4 package, compared with the original EC solver and checked the normal field files in Chromium. Accepted the local experimental implementation only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-mud-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-mud-20261230.json)
