# How much does the turbulence time step matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-refinement-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Evaluating turbulent decay midway through each step removed most of the numerical error. The same sediment forecast still lost.

## Question

Can evaluating turbulent decay midway through the step prevent a slack-water numerical error from changing the sediment verdict?

## Method

Compare one, four and eight midpoint steps with the original frozen-rate integral and unchanged instantaneous response.

## Measured

Check the known slack solution, closure, modeled peaks, station errors and overall differences between refinements.

## Results

The synthetic test used a four-metre column of water and an initial friction speed of 0.02 m/s. Its exact decay made the numerical shortfall visible without using a gauge.

The largest change at any of the five output stations between four and eight substeps was 0.00012 mg/L. The largest change in the peak itself was below 0.00005 mg/L. All replays passed mass accounting.

The paired root mean square error stayed at 5.631 mg/L against 4.799 for the most recent reading.

## Physics

The first test lost 7.25% of the energy predicted by the exact slack solution in five minutes. Even 32 substeps missed the 0.1% tolerance. Four midpoint substeps gave a 0.044% error and eight gave 0.011%.

## Prediction

Four and eight substeps agreed within 0.00012% on the tested error scores. Both gave a regional root mean square error of 6.2825 mg/L against 6.2614 for the control.

## Decision

Preserve the numerical check. Do not introduce the experimental turbulent energy calculation.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

The refinement isolates the energy step. The water, release and transport intervals remain five minutes.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, then replay and score the trusted archived inputs. The driver checks the numerical evidence against its recorded digest.

## Record history

- 2026-12-30 · Registered before evaluation at 15:20 UTC.
- 2026-12-30 · Closed at 15:35 UTC. Preserve the numerical check. Do not introduce the experimental turbulent energy calculation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-refinement-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-refinement-20261230.json)
