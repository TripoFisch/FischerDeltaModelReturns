# Does sampling a point fix the missing Old River pulses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-monitor-point-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All 229 high Old River optical readings exceeded the largest modeled value in any of the six cells at the same times.

## Question

Can the observed optical peaks be found anywhere inside channel 90 when the instrument saw them?

## Method

Expose existing point samples at the registered positions and check interpolation against every cell. Keep the nominal channel, clocks and all particle physics.

## Measured

Compare both errors, sustained episodes, local cell ranges and all five stations against holding.

## Results

Shifting a cell toward the stored start reduced regional error to 6.224 mg/L without a station-period loss over 1%. It still lost at the later Old River sustained events. The opposite shift gave 6.265.

On the 17,128 paired readings the nominal location gave 5.593 mg/L and the cell shift 5.573. Holding the most recent reading gave 4.799.

All three simulations reproduced the original channel digest. A shared scoring reader required an additional intervention run that this study did not perform. The independent single-run reader verifies the original digest directly and labels the duplicate score column as an alias. A Boolean serialization failure was repaired without changing the computations.

## Physics

The entire modeled reach averaged a maximum across cells of 4.64 and 5.76 mg/L on the two periods' high quarters. The corresponding optical estimates averaged 24.38 and 26.51. Moving an interpolated point along this reach cannot recover those values.

## Prediction

Using nominal points reduced regional root mean square error from 6.261 to 6.245 mg/L. Projecting the overlay and sample positions gave 6.241 and 6.241. The change lost at Mallard Island and did not resolve the Highway 4 peaks.

## Decision

Keep the original scoring and position records. Check the optical conversion range and the quantity of material the observed concentrations would require.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

The channel model averages across depth and width. Real transverse structure or a different optical response can lie outside the calculated envelope. The comparison does not identify a specific bad sensor.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 16:50 UTC.
- 2026-12-30 · Closed at 17:02 UTC. Keep the original scoring and position records. Check the optical conversion range and the quantity of material the observed concentrations would require.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-monitor-point-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-monitor-point-20261230.json)
