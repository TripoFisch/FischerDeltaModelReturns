# Separate salt delivery, tidal swings and sampling in the marsh

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delivery-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The mapped marsh lowered mean conductivity along the middle reach. That helped in August and September and hurt in November.

## Question

Why did the mapped marsh improve tides and worsen November conductance?

## Method

Use unaltered 300-second outlet volumes and the original quarter-hour station series. Compare the four hydraulic changes on an identical support.

Separate successive 25-hour means and within-block variation twice. Check two outlet directions, National Steel flow and two sites either side of the gates.

## Measured

Squared conductivity error, sensitivity to one point, simulated directional exchange and discharge timing.

## Results

On November 2 the Roaring River mean error moved from −411 to −769 µS/cm. Changes in successive 25-hour means explained 114.5% of the extra squared error. Improved short-period variation offset the remaining 14.5%.

This full-window result survived changing the assumed inlet depth, shifting block boundaries, removing the most influential sample and moving the operator across the gates. On days 3–5 the explanation was stable at Roaring River and unstable at National Steel.

The turns reduced inlet volume by 1.79 million m³ and the island alone by 0.37 million. Water-weighted conductivity fell 81 µS/cm with turns and 274 with the island. Together they reduced inflow 2.21 million m³ and lowered the inlet estimate 396 µS/cm.

The same operating rule realized different radial states on 84 of 4,032 steps as pressure changed. An initial equality assertion caught this distinction. The final check records these changes.

## Physics

Both simulated flow directions had lower discharge errors and higher conductivity errors at National Steel on November 2. This is consistent with a delivery problem. Gross flows and sampled conductivity cannot establish the true salt load.

## Prediction

This decomposes a known replay discrepancy. No new forecast was scored.

## Decision

Test realized gate commands and exchange independently. Keep the two gauge operators separate.

## Limitations

Historical replays informed the question. Conductivity is a proxy for salt and the station times do not resolve individual transport steps.

## Reproduction

With the original base, bend, bank45, barct, deepct and reedct gate monitors in the isolated compute directory, run python -Bu delivery.py. The driver checks monitor signatures, observation clocks, signs and both directional sums.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Identified responsive controller positions, recomputed with positions recorded and preserved both block and location comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delivery-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-delivery-20261229.json)
