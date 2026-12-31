# Can the deep channel retain its bottom temperature while heat enters through the surface?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-diffusion-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Limiting the time available for turbulent mixing improved the shallow and eastern temperature profiles. It still carried too much surface cooling to the bottom of the deep San Pablo channel.

## Question

Does limited vertical exchange protect bottom conditions without requiring an artificial return of heat?

## Method

Use the same four depth groups and issued currents for a twelve-hour calculation and three four-hour restarts. Apply the full atmospheric heat rate at the top. Compare vertical water flow alone with diffusion driven by wind and bed stress. Test shorter exposure based on the time water spends in each cell. Repeat with estimated sunlight.

Compare the results with the same depths in the original forecast and separately measure changes from water transport without heating. In a diagnostic, return all bottom changes to the next group after each step. Measure both the amount of heat returned and how much travels from cooler to warmer water.

## Measured

Prescribed and redistributed heat, bottom changes and profile discrepancies against the original forecast for all 23 footprints.

## Results

Even with no added diffusion, water transfers changed the bottom temperature of the deep San Pablo channel by 0.0057°C root mean square after twelve hours. Full diffusion increased its discrepancy from the original forecast from 0.147 to 0.202°C. Limiting turbulence by exposure time brought this back to 0.198°C. The upper group improved from 0.179 to 0.121°C.

Limiting exposure reduced the discrepancy for the whole temperature profile from 0.447 to 0.218°C in shallow San Pablo and from 0.097 to 0.065°C on the eastern survey corridor. Across all supported water the discrepancy fell from 0.160 to 0.134°C. In the deep channel it grew from 0.147 to 0.149°C.

Restoring the bottom after each diffusion step required repeated internal transfers totaling 12.8 times the magnitude of the applied surface heat. About 30% moved heat from cooler toward warmer water. The same energy could cycle repeatedly. Both treatments conserved the total input.

Limited exposure worsened the deep bottom discrepancy in two of three short restarts. In the final four hours, adding estimated sunlight to the limited calculation produced a worse depth mean than unheated transport in every one of the 23 overlapping areas.

Both runs gave identical reports. Fourteen small tests and the independent checks of heat and bottom budgets passed. The unheated temperature and salinity controls remained identical.

## Physics

Conserving heat did not guarantee credible movement between layers. Holding the deepest group unchanged required overriding the heat carried by water and moving some heat against the local gradient.

## Prediction

No independent measurements or competing forecasts were scored.

## Decision

Keep the original forecast. Seek measured currents and temperature at several depths during flood and ebb and time-varying atmospheric heat exchange before choosing a correction.

## Limitations

All comparisons use one NOAA forecast. There were no observed temperature profiles or independent model issues in this test. Overlapping areas and restarts reuse the same forecast.

The archive supplied bed stress every four hours and initial wind but no vertical diffusivity. We estimated mixing from shear, starting density, local depth and friction. The exposure estimate depends on the mesh. Only the new heat was diffused.

## Reproduction

The study guide gives the frozen inputs, commands and earlier controls. Use the offline verifier to check both heat sources, the four forecast windows and every bottom budget.

## Record history

- 2026-12-31 · Registered finite vertical diffusion, exposure alternatives and bottom controls at 2026-12-31T12:04:19+00:00.
- 2026-12-31 · Completed the finite vertical exchange and bottom tests at 2026-12-31T12:13:17+00:00. The deeper loss and artificial return rule out operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-diffusion-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pressure-diffusion-20261231.json)
