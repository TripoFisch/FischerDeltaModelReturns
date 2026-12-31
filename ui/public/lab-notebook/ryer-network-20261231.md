# Does the missing northern waterway explain Shag Slough’s weak simulated tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-network-20261231.html) · Forecast scoring · 2026-12-31 · completed

The mapped connection alone made Shag Slough worse. Dividing the island’s existing storage between two levels cut the flow error nearly in half. The combined wetlands also improved Ryer timing but missed other rivers.

## Question

Does connecting the upper arms explain the tidal error, or does delayed wetland filling matter more?

## Method

Run ten frozen hydraulic alternatives and six matching alternate-position controls. Keep the 553 original operated reaches, warmup and source histories, then alter just the prescribed connections and storage. Verify conservative fluxes, mapped reproductions and both gauge positions.

Compare complete development windows against measurements, Sturgeon’s unmodified and split controls and the same-file DSM2 trajectories. Preserve the shorter November 19 window, clock support, timing and adverse changes by site.

## Measured

Discharge RMSE in m³/s, centered stage error in metres, unadjusted bias, strong direction errors, semidiurnal amplitude and timing, water conservation and station coverage.

## Results

All 66 numerical trajectories passed the storage and reproduction checks. Across supported starts the connector alone increased Shag discharge RMSE from 94.11 to 97.69 m³/s. Redistributing the existing Liberty Island surface cut it to 46.89. Nine of ten discharge sites improved, while Miner worsened by 0.74 m³/s.

In the four later windows, combining all three storage interventions with the mapped Prospect geometry reduced Ryer error from 567.51 to 212.20 m³/s against DSM2’s 567.81. The main semidiurnal oscillation arrived four minutes early instead of 33 minutes early on average. Shag fell from 94.95 to 36.33 against DSM2’s 94.95. The alternate gauge placement also improved.

The same later comparison cut Sutter from 48.02 to 28.42 m³/s, Miner from 98.73 to 29.22 and Sutter strong sign misses from 955 to 211. Steamboat worsened from 41.55 to 44.39. Discharge improved at five of ten sites while centered stage improved at all ten. The largest discharge loss was 15.50 m³/s at Delta Cross Channel, where only one later start was supported.

## Physics

Separating the northern tide from the southern tide matters even when the original area curve is preserved. Storage south of the meter can improve the downstream timing while worsening flow at the meter.

## Prediction

Promising local replay results passed neither the full regional screen nor the requirements for live forecasting. Early application of the Prospect geometry also failed the Miner test.

## Decision

Keep the official solver unchanged. Retain the partitioned Liberty and combined calculations as research leads. Check actual depth and path resistance, local water coverage and the other five discharge losses before an independent trial.

## Limitations

The linearized marsh surfaces, distributed areas, representative lengths and idealized clearance are scenario bounds. The first estimates use an adjacent profile, not surveyed channel sections. Control of station movement and actual commissioning dates is incomplete.

These windows were available during development. September 3 lacked sufficient Shag data. Only two later windows at Steamboat and one at Delta Cross Channel qualified. A pooled result can hide an important station loss.

## Reproduction

Follow README.md for the exact source dependencies, six eligible clocks and ten modes. Run the numerical budget screen before station scoring and reproduce the aggregate decisions using verify_island.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the official solver unchanged. Retain the partitioned Liberty and combined calculations as research leads. Check actual depth and path resistance, local water coverage and the other five discharge losses before an independent trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-network-20261231.json)
