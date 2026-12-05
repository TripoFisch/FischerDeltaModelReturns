# Sacramento storage and managed-water follow-up

This experiment tests unchanged, independently measured mainstem storage assumptions on the five original April/November budget masks, including the November transfer window that the earlier storage calculation did not cover separately. It also tests whether public canal records support an independently forced managed-water calculation. These events have already been examined; this is accounting diagnosis, not forecast validation.

The [plan](plan.json) was [frozen](freeze.json) at `2026-12-05T01:29:59.035818Z`, SHA256 `13530f2335e4fb7aa1d4a64b187c9f11c5f5dd374396aae61cb21ba4f6bf2367`, before new canal-value retrieval and the new transfer storage calculation. No residual-derived source, width, delay or return fraction is allowed.

## Methods and gates

The zero-storage, p10, median and p90 width cases reuse the original three gauge-section widths and reach lengths. The tangent integral is `deltaS = L/6 * ((2*Wu+Wd)*deltaHu + (Wu+2*Wd)*deltaHd)`. Temporal station differences cancel constant datum offsets. They do not establish absolute cross-station elevations, a floodplain water surface or connected wet area. The upper ledger is corrected as measured inflow minus outflow minus storage gain; negative storage change releases water.

Every original covered interval must retain stage support. Missing stage blocks the complete-mask result rather than creating a smaller-support apparent improvement. The four earlier storage totals must reproduce within `1e-5 m3`, and neighboring-reach cancellation must close within that tolerance. The new November transfer result uses the same stages and widths without tuning. Width quantiles are sensitivity cases, not proven reach-wide bounds; the geographic line postdates April and omits Sutter, floodplain, bank and tributary storage.

Managed-source candidates are the independently identified [Sutter Butte Canal](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SBC) and [Richvale Canal](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RCO) daily mean flow, sensor 41. Each has fixed March–April and October–November retrieval periods, with 7/30-day antecedent windows. Three frozen source-day label cases, minus one/zero/plus one day, retain unverified daily timestamp semantics. Full covered source days contribute their recorded volume; partial days have allocation bounds from zero to the full daily volume. A uniform allocation is a separate assumption. Missing/flagged/conflicting/negative values block totals.

These are canal intakes, not measured returns below BSL. Some water goes toward Butte Creek, so adding its eventual return again could double-count the measured BSL boundary. Upstream river releases are already measured at FSB. Unknown losses, destinations, transit and stored water preclude turning intake capacity into an outlet hydrograph. No canal term enters the existing river budget.

## Source availability outcome

All four CDEC daily requests succeeded, returning **254 rows, all `-9999`**. Their metadata says the daily series is current, but the requested periods contain no usable daily values. Managed-volume and antecedent estimates therefore remain **unknown**, not zero. The [source audit](source-audit.json) and [immutable evidence archive](source-evidence.tar.gz) retain source bytes, URLs, retrieval times and failures.

Other public sources do not close this current-history gap:

- USGS metadata for Thermalito canal gauges 11406880/11406890/11406900/11406910 ends September 30, 2025, before these events.
- [Sutter Extension Water District](https://sutterewd.com/) links genuine public SB88 diversion telemetry. The retrieved archive contains 2020/2021/2023/2024 files, with no 2026 history. Historical operating patterns are not substituted for current operations.
- DWR's rolling weekday dispatcher reports contain daily diversion totals, but a complete historical archive for the event was not verified. Water-transfer proposals are also not observed delivered-flow records.

Direct Sutter storage remains gated. The independent [datum audit](../river_measurement_audit/source-audit.json) verifies BSL's NAVD88 history, but does not establish a gauge-zero tie for SB1–SB3. Their published station elevation is not a stage datum. Historical CVHS polygons may be leveed polders rather than the bypass's connected wet area; the 2019 survey service did not supply usable survey points in the attempted retrieval. No fitted area converts the unexplained residual into storage.

## Observed storage results

The compute run passed all eight tests and retained all five original masks. Four previously reported storage totals reproduced within `3.73e-9 m3`; adjacent-reach cancellation was within `7.46e-9 m3`. See the [compact result](results/20261204-summary.json), [complete compressed result](results/20261204-full-results.json.gz), [declaration](results/declaration.json) and [execution receipt](results/receipt.json).

All entries below are signed unresolved mean water-budget residuals in **m³/s**, not forecast errors. The unchanged median measured-width case is shown alongside zero storage; the full result retains p10/p90 cases.

| Original window | Covered hours | Wilkins–Verona zero → median storage | Verona–Freeport zero → median storage | Whole reach zero → median storage |
|---|---:|---:|---:|---:|
| April pre-origin | 68.25 | −22.674 → −12.379 | −0.803 → +3.738 | −23.477 → −8.641 |
| April release | 186 | +21.956 → +0.866 | +8.602 → −13.808 | +30.558 → −12.942 |
| April later storm | 123 | −36.554 → −44.404 | −20.291 → −24.637 | −56.844 → −69.041 |
| November full | 303 | −60.791 → −53.930 | +2.717 → +4.811 | −58.074 → −49.119 |
| November transfer | 246 | −69.544 → −57.568 | +6.821 → +11.328 | −62.723 → −46.240 |

The new November transfer calculation gives **10.606 million m³** of upper-mainstem release under the median-width assumption, accounting for **17.22%** of the original **61.588 million m³** deficit and leaving **50.982 million m³** unresolved. The fixed p10/p90 width cases leave 51.815/49.113 million m³, respectively. These are old gauge-section tangent sensitivities, **not** measured total connected storage or uncertainty bounds. Sutter and lateral storage are still absent.

The lower reach worsens in every median-width comparison. April's later storm worsens in both reaches and their combined exterior budget. These harms remain evidence; no width is selected to minimize the residual. Storage belongs in the conservation accounting, but this approximation does not establish closure or better forecasting. Managed returns remain unquantified because the source-data gate failed.

Decision: retain measured temporal storage accounting and its unresolved terms; acquire a current connected Sutter/Natomas geometry/datum/operation package and actual return or gate histories before adding a new flux. Do not patch the remaining 50.982 million m³ into runoff, diversion bias or a tuned storage coefficient. Production parameters remain unchanged.

## Reproduction

Use the original stage observation directory, the full prior attribution JSON and the new canal cache. Preserve fresh output directories:

```sh
python tools/validation/sacramento_storage_operations/fetch.py CANAL_OBSERVATIONS
python tools/validation/sacramento_storage_operations/run.py \
  PRIOR_ATTRIBUTION_RESULTS_JSON STAGE_OBSERVATIONS CANAL_OBSERVATIONS OUTPUT
python -m pytest python/tests/test_sacramento_storage_operations.py -q
```

Eight focused tests cover missing versus zero, daily labels/units/flags, partial-day allocation, all clock cases, original-mask retention and storage sign/exterior cancellation. The compute run used 0.315138 CPU seconds and 49,053,696 peak bytes with one-CPU and 8 GiB caps. Normal worker and GEFS timer were verified active afterward. The requested 600-second `RuntimeMaxSec` limit was ineffective for the selected systemd `Type=oneshot`; this warning is retained in the execution receipt. Actual start/end were within the same timestamp second. Future oneshot jobs must use `TimeoutStartSec` rather than claiming an effective `RuntimeMaxSec` cap.
