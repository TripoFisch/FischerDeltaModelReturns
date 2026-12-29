# Can Sturgeon predict a measured flow split at a right-angle branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-one-20261229.html) · Suisun Marsh · 2026-12-29 · completed

At all three measured sets of outlet levels the plain one-dimensional tee drew water back from the main outlet. Two loss models restored the direction, but sent too much down the side branch.

## Question

With total inflow and downstream levels fixed in the laboratory, does the stock junction send the right amount of water down each branch? Would localized loss or jet contraction help?

## Method

Run the native three-channel Saint-Venant network using a common junction stage. Compare unmodified resistance with two limits on side entrance losses, all at two resolutions. Check roughness, forcing and pressure uncertainty.

## Measured

Branch share and confidence sensitivity, level at eight independent cross sections, side and main flow directions, steady throughflow, resolution convergence and mass closure.

## Results

The side branch took 14.9%, 30.8% and 40.9% of the measured inflow. Sturgeon’s unaltered tee predicted 219.4%, 203.3% and 198.0%. It conserved water only by drawing additional water upstream from the main outlet.

Adding one side-velocity head gave 76.5%, 91.0% and 89.6%. The sharper contraction gave 60.7%, 73.3% and 72.2%. Mean absolute misses were 56.9 and 39.9 percentage points. Even a constant half split missed by less, at 21.1 points.

No nominal result entered its measured discharge band. Across the eight independent sections per setting, the loss trials missed level by 6.61 and 6.62 mm on average. Twice the resolution changed the physical shares by less than 0.001 percentage point. Adjusting roughness, inlet flow and the outlet averages did not rescue the estimates.

Still and symmetric outlets passed. Reversing two artificial outlet levels reversed the predicted flow as expected but did not settle by 240 seconds. Three low-branch sensitivity runs also failed settling at smooth roughness, median outlet depth or 3% lower inflow with the plain junction.

## Physics

The straight jet carries momentum even when the downstream main water surface stands higher than upstream. The common-stage closure cannot sustain that flow in this short apparatus. Extra side resistance alone does not reproduce the pressure and momentum across the opening.

## Prediction

Every registered alternative is rejected for this split. The sign error is too large for a three-percent discharge uncertainty to explain. This comparison is conditional on the measured tail levels and the indexed profiles.

## Decision

Do not transfer a calibrated side loss or the common-stage assumption as a validated fork solution. Next test the native two-dimensional water equations over the measured geometry. No operational settings changed.

## Limitations

The apparatus has a shallow acrylic bed and short controlled tails. No vegetated bank, density effect or tidal reversal is imposed. Source tables refer to measured discharge to within 3%.

## Reproduction

Follow the physical flume instructions. Existing files include all 72 measured runs across three settings, eight numerical or input choices and three closures, plus four artificial controls.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Synthetic unequal tails did not settle as required. Before running the measured tests, barred all advancement while retaining all three planned diagnostics.
- 2026-12-29 · Verified all three measured splits at both mesh resolutions and six other input settings. Rejected all three closure hypotheses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-one-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-flume-one-20261229.json)
