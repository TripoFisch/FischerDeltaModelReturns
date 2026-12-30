# Does heat stored in river sediment change the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-heat-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Allowing heat to enter and leave the riverbed lowered temperature error by 3% in six development replays. It still trailed holding the last reading.

## Question

Does heat stored in shallow sediment help explain temperature errors across the Delta?

## Method

Use five conductive layers, a bottom-only alternative and a slab that represents one daily cycle. Keep weather and inflows fixed.

## Measured

Compare errors at six thermometers across six development periods. Track energy in water and sediment and verify the total.

## Results

Across 43,219 measurements, the mean station root mean square error averaged across six dates fell from 1.052 to 1.020 °C. Five dates improved. October 18 worsened from 0.748 to 0.767 °C. The largest average increase at any thermometer was 1.52%.

Day one fell from 0.890 to 0.855 °C, days two through seven from 0.880 to 0.853 °C and days eight through fourteen from 1.112 to 1.078 °C. On common station coverage, the full-period score was 1.001 °C against 0.920 °C for a held reading. On days eight through fourteen those errors were 1.062 and 1.055 °C.

Using horizontal area produced 1.021 °C and a single slab scored 1.044 °C. The largest relative heat budget discrepancy in these trials was below four parts per billion. A separate column test verified equilibrium, dry contact, varying wet area and insulated heat conservation.

## Physics

The five layers allow heat to move between the bed and the water without creating a deep heat source. The water debit equals the bed gain. Wet contact changes with the tide while the amount of modeled sediment stays fixed.

## Prediction

The primary test met the prespecified internal criteria. A small gain during late summer and fall does not establish an improvement year round or in operational forecasts.

## Decision

Retain the five-layer calculation for research and test additional start dates and sediment conductivities. Keep it out of the default solver.

## Limitations

Unknown bed material and temperature. Retrospective hydraulics and later observation retrievals preclude an issued forecast claim.

## Reproduction

Recreate the six inputs with delta_quality_paths_20261230/replay.md. Include that directory and delta_heat_mud_20261230 in PYTHONPATH. Run column.py and then experiment.py with the month-day, lab48 parent directory, reference observation database and new output directory for each start. Pass the new output directory to summary.py. Verify the six control channel hashes against wired.json.

## Record history

- 2026-12-30 · Registered before evaluating any bed runs.
- 2026-12-30 · Retain the five-layer calculation for research and test additional start dates and sediment conductivities. Keep it out of the default solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-heat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bed-heat-20261230.json)
