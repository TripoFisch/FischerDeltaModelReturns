# Is the local sensitivity at Holland an artifact of when energy dissipates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-plume-split-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing when energy dissipates reduced sensitivity to the numerical step. Sediment forecasts still lost on the same observations.

## Question

Does sharing dissipation across both sides of transport recover the refinement threshold and improve concentration error?

## Method

Use symmetric half steps of the exact nonlinear decay on either side of conservative transport, adding half the power before each decay. Keep the same 250 m geometry and stable fractional transfers.

## Measured

Repeat the prior controls and both moving nonlinear sediment processes at standard and doubled substeps. Require unchanged issue state, energy and sediment closure, five-site refinement and all broad checks.

## Results

Erosion missed the numerical checks. The largest station change when doubling substeps moved from 0.1542 to 0.0526 mg/L, with the new maximum at HOL on the run starting 2026-11-19.

Suspension passed the numerical checks. The largest station change when doubling substeps moved from 0.0573 to 0.0450 mg/L, with the new maximum at HOL on the run starting 2026-11-19.

Across 17,745 matched optical readings, the station-balanced mean root mean square error for the control was 6.2614 mg/L. Erosion gave 6.2679 and settling inhibition gave 6.2947 mg/L.

Holding the last observation gave 4.7992 mg/L on the common 17,128 observations. The control gave 5.6095, erosion 5.6206 and inhibited settling 5.6458 mg/L.

## Physics

Sharing power and dissipation across both sides of transport brought settling inhibition inside the local threshold of 0.05 mg/L. Erosion remained slightly outside it at Holland Cut.

## Prediction

Both physical responses increased regional errors and lost more than 1% in at least one metric on every Holland start. The result persisted after halving the step.

## Decision

Reject these adjustments for prediction. Keep the split test as a numerical reference.

## Limitations

A split update still uses piecewise constant sources and first-order water transport. Two resolutions test sensitivity only.

The driver and clocks are historical development inputs. All scores are against optical proxies. Two resolutions do not establish full numerical convergence.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 17:43 UTC.
- 2026-12-30 · Closed at 17:48 UTC. Reject these adjustments for prediction. Keep the split test as a numerical reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-plume-split-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-plume-split-20261230.json)
