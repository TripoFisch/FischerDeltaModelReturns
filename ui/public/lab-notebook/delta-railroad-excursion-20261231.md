# Can Railroad Cut alone explain the rise in salt at Middle River?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-railroad-excursion-20261231.html) · Forecast verification · 2026-12-31 · completed

The measured currents help time a salt pulse. In late December 2021 the northern reading often could not supply the whole rise, even allowing instant travel. Keep the model unchanged while checking water retained from earlier tides, lateral inflows and probe differences.

## Question

Can velocity in either lane indicate when water from channel 259 might arrive at Middle River?

## Method

Use approved quarter-hour records from the 2021–22 drought barrier campaign. Track conductivity at Railroad Cut and Middle River, with independent velocities in the north and south lanes. Use the first two periods to estimate a common dilution fraction for each rule.

Test the published sign convention. Check the alternative orientation against separate water levels and acceleration plus friction before redoing the timing comparison. Report the original failed direction as well.

Register a distributed arrival calculation using the mapped distances and dispersion lengths. Test on two more disjoint periods. Compare simple delays, individual lanes, and a clock with no time-varying supply.

After inspecting those comparisons, bound the rise potential of every mixture of the northern water and initial Middle River water. Repeat with earlier readings and generous allowances for sensor differences.

## Measured

Event-weighted root mean square error in specific conductance in µS/cm, travel times, level and current correlations, and sampled values outside the possible mixture range. The clocks use observed currents during each event.

## Results

Assuming native positive velocity was eastward failed. All travel rules tied holding the initial reading on 52 later tides. Interpolated levels instead favored negative toward Middle River. The two-lane correlations ranged from −0.97 to −0.94, although one endpoint alone gave the opposite sign.

In the working direction, north velocity gave 12.46 µS/cm error on 53 later tides versus 16.84 with fixed speed and 23.98 holding steady. It lost to immediate response by 0.04 in the January window.

On 44 fresh tides a dispersed front cut error from 18.76 to 17.60 versus one arrival. Holding steady gave 26.71. The fixed-speed spread still won the second period by 0.038. An identical pulse on every tide beat the measured-source rule in December and lost badly in January.

During December 15–28, 2021 the measured rise exceeded the instantaneous mixture limit on 17 of 26 tides, by up to 32 µS/cm. Sixteen exceeded it allowing ±5 µS/cm at each sensor, eight with ±2% and none with ±5%.

Among 40 final tides with full history, allowing the previous 25 hours of water at both stations reduced the number exceeding the ±5 µS/cm bound from 16 to 3. This cannot prove where that water came from.

## Physics

A pulse needs sufficient time to reach the junction. Dispersion gives it an early leading edge. Neither a delay nor mixing can create an arbitrary salt concentration from a limited range of source water.

## Prediction

The available evidence does not identify a unique velocity, flow direction in the provider metadata, sensor path or source fraction. No forecast was revised.

## Decision

Keep the model and gauge assignments. Verify both current directions and measure the southern lane. Test conserved salt carried through reversal against independent observations before changing the solver.

## Limitations

One northern conductivity probe cannot identify the southern concentration. Off-junction water levels do not certify the USGS velocity sign. No station accuracy specification was inferred from the sensitivity checks.

The pressure, timing and mixture tests share a campaign. The final envelope was designed after seeing the scores. Other branches, pre-existing gradients, unobserved peaks or measurement differences could explain the excess.

These are within-tide reconstructions. They use later measurements, so they cannot be used to score an issued forecast or to compare Sturgeon with DSM2.

## Reproduction

Run the twelve checks and, if the historical USGS files are available, the three calculations in README.md. All fifteen output files reproduced with a three-channel geometry extract.

## Record history

- 2026-12-31 · 11:17 UTC · Registered before the first station comparison. SHA-256 1c47770f7a21cbb80205cae9df9f408017a33692ce0444680e504dfb512c2790.
- 2026-12-31 · 11:21 UTC · Registered independent stage checks after the original timing test failed. SHA-256 7f61b4b408fc599e90c94267927d3158d51b09b378bc167272e26531b5e37233.
- 2026-12-31 · 11:26 UTC · Registered the dispersion and supply tests before retrieving the final periods. SHA-256 4f4eac5d515e7895b4764de4fb5c8f1403bd1709ec151d2b1bbaeb02cf2cdda4.
- 2026-12-31 · 11:28 UTC · Eight synthetic controls passed before retrieving the two final periods. SHA-256 of front.py 1b00caea3fc81ebaa4f37702614fbf35bb5faf69b951ada2a0437a08a723ad29.
- 2026-12-31 · 11:30 UTC · Registered an exploratory supply envelope after seeing all timing results. SHA-256 c1b35d65711b4d87f539bc450e45b0fdc0289fd1e08ff25b57f72ae9509b5243.
- 2026-12-31 · 11:34 UTC · Closed as a historical field reconstruction. Both orientations and unsuccessful tests retained. No changes to solver, forecasts or station signs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-railroad-excursion-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-railroad-excursion-20261231.json)
