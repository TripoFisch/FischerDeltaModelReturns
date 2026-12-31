# How much can the return of displaced water help?

**Very little of the temperature discrepancy went away.** In the 31 shallow San Pablo volumes, a four-group calculation using current local composition for unmatched water missed the original forecast by 0.425°C. Temporary storage at cells touching a boundary brought that to 0.424°C. Even if every cell had room to store and return water, the discrepancy stayed at 0.419°C. Holding the initial temperature was closer at 0.274°C.

We repeated the [earlier tracer transfer](../bay_pressure_march_20261231/README.md) for 31 December 2026, 07:00–19:00 UTC, and for three separate four-hour windows. The reference consists of **the originating NOAA forecast fields**. There were no independent gauge readings. These comparisons cannot identify a better operational forecast.

## What changed

Some of the water required by the forecast's change of local storage differs from what enters and leaves on the reconstructed currents. We made no change to those currents. At each step, a positive difference requires an additional supply. A negative difference moves water out of the active pressure volume.

The [protocol](PLAN.md) and [calculation](storage.py) distinguish five possibilities. All outgoing water leaves at the current local concentration.

* **Local** uses the current local concentration for all unmatched inflow.
* **Fixed** uses the starting concentration at that same place for every unmatched inflow.
* **Bank** stores outgoing water at cells touching the original boundary, including open boundaries. A store starts empty, mixes its contents and returns them when water is needed. Overflow still leaves. A shortfall still requires an independent supply at local concentration.
* **Half** and **full** apply the store everywhere. Each store can hold up to half or all of its local issued water-volume excursion, the difference between maximum and minimum volume in the window. The bank case uses the full allowance only at the boundary.

That bound represents the tide over one equal plan area. It is a sensitivity allowance. The source grid supplies neither a measured side area nor evidence of a real neighboring marsh. The calculation could retain water that in reality would leave the domain. Interior applications are particularly speculative. A smaller physical store would return less water.

The higher bound on all incoming water, including the additional supply, required 3,197 steps for the 12-hour test. Every comparison below uses the same clock. Local and retained inventory plus external gains and losses must reconcile. The maximum allowed scalar amount discrepancy is five parts in a trillion. The temperature ledger uses volume times temperature, without surface heating.

## Where the water went

The [full report](probe.json) lists volume budgets in cubic metres for every footprint. These are integrated movements over twelve hours. They include repeated movements of the same water.

| Water in millions of cubic metres | Shallow San Pablo, bank | Shallow San Pablo, full | All supported volumes, full |
| --- | ---: | ---: | ---: |
| Additional inflow required | 2.722 | 2.722 | 593.623 |
| Supplied by return | 0.062 | 1.019 | 345.709 |
| Remaining outside supply | 2.661 | 1.703 | 247.914 |
| Additional outflow | 1.571 | 1.571 | 846.481 |
| Overflow or water without a store | 1.488 | 0.000 | 247.716 |
| Inventory at the end | 0.021 | 0.552 | 253.056 |

The bank case returned just 2.27% of the required unmatched inflow in shallow San Pablo. Both half and full storage returned 37.45% there. Across the 6,916 volumes with complete geometric support the full allowance returned 58.24%, compared with 2.17% for bank storage. Across all 8,170 pressure owners including the incomplete external area, full storage returned only 3.12%. The unmatched movement there dominates, so a single domain total would hide the supported result.

## Concentrations after twelve hours

These root mean square discrepancies use final water volume as weight. Smaller is closer to the source forecast. The four moving depth groups share a vertical exchange calculated from the water balance.

| Four-group comparison | Hold | Local | Fixed | Bank | Half | Full |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shallow San Pablo temperature, °C | 0.2742 | 0.4248 | 0.3967 | 0.4235 | 0.4190 | 0.4190 |
| Shallow San Pablo salt, practical units | 0.2362 | 0.0416 | 0.0286 | 0.0407 | 0.0359 | 0.0359 |
| San Pablo core salt, practical units | 0.0952 | 0.0324 | 0.0356 | 0.0325 | 0.0329 | 0.0329 |
| All supported temperatures, °C | 0.1597 | 0.1344 | 0.1305 | 0.1342 | 0.1334 | 0.1334 |
| All supported salt, practical units | 0.4265 | 0.1777 | 0.1727 | 0.1776 | 0.1771 | 0.1770 |

Full storage reduced the shallow warm shift from 0.418°C to 0.413°C. The mean still represented 97% of the squared discrepancy. With one depth mean the shallow temperature difference moved from 0.436 to 0.430°C. Weighting the whole footprint by area instead of volume left every moving temperature case behind holding. In the last four-hour restart, full storage raised the four-group shallow temperature discrepancy from 0.2498 to 0.2503°C.

The fixed composition assumption helped several totals but worsened four-group interior Suisun salt from 0.567 to 0.581 and deep San Pablo salt from 0.0324 to 0.0356. Full storage also hurt salt in both the channel and core of San Pablo and temperature in the deep eastern transfer corridor. The geographic masks overlap. Their counts are not independent skill scores.

**Decision.** Do not change the model from these results. Temporary water retention alone left the common shallow warm discrepancy in place. Test net heat exchange separately and obtain actual lateral storage and boundary composition before representing marsh storage in a forecast.

[Notebook record](../../../docs/lab-notebook/entries/bay-pressure-storage-20261231.json)

## Reproduce the test

First run the offline checks from the repository root. This needs only Python’s standard library and the existing [matched-clock report](../bay_pressure_march_20261231/common.json).

```sh
python -IB tools/validation/bay_pressure_storage_20261231/verify.py
```

For the full run, keep the original forecast and the same private read-only inputs in FIRST, DATA, GEOMETRY and RAW as in the [preceding reproduction guide](../bay_pressure_march_20261231/REPRODUCE.md). Use that environment and a new, empty OUT directory. The alternative clock now limits all incoming water, including externally supplied water. Field hashes match the same starts and targets.

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_pressure_storage_20261231"
survey="$v/bay_strait_20261229/sections.json"
export PYTHONPATH="$study:$v/bay_pressure_march_20261231:$v/bay_resolved_corridors_20261231:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -BPs "$study/check_storage.py"
python -BPs "$study/probe.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$OUT/probe.json"
python -IB "$study/verify.py" "$OUT"
cmp "$OUT/probe.json" "$study/probe.json"
```

The [ten exact tests](check_storage.py) check delay and return, local and zero-storage equivalence, retention through a reversal, different donor concentrations, capacity and an unsafe time step. The [offline checks](verify.py) verify the two layer counts, the source-profile chain, mask coverage, storage limits and signed water and concentration budgets. Both runs of the forecast-grid diagnostic produced matching report bytes.
