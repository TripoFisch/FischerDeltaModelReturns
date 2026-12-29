# Would Bay floodplain flows change under equal wave steps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bay-wave-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The archived Bay setup uses a semi-implicit wave solver. The proposed explicit-step change never altered that solution. On separate active grids it improved some depth checks at the cost of worse discharge or volume checks.

## Question

Which native Bay paths use explicit stepping, and what happens on the original grids under real tidal forcing?

## Method

Trace actual solver selection. Compare matched original and equal-step isolated grids over unchanged seasonal water levels, with semi-implicit identity checks and cost controls.

## Measured

Volume, local depth, wet area, reversal, opening flux, timing sensitivity and CPU cost.

## Results

All three original water and conductivity histories repeated exactly. New Hope and west of Snodgrass were the only two active grid configurations in those archived runs. They remained dry during the short isolated tests. The separate McCormack-Williamson and three Bradmoor grids tested other settings without implying they ran in production.

The 18 matched 48-hour tests and one longer Bradmoor test all passed the water and validity checks. The original and candidate semi-implicit arrays were identical in all 19 comparisons. No active explicit-grid case passed the joint depth, flow, volume and cost criteria.

The 216-hour reed test for August 19 included the initial seven days and 576 five-minute samples after launch. At the ordinary 300 s interval, the two explicit kernels differed by 1.53 mm RMS depth and 0.063 m³/s RMS flow. These are numerical differences between kernels.

Using each kernel’s own 18.75 s trajectory as its finer reference, its 300 s depth discrepancy fell from 37.56 to 9.24 mm under the proposed step. The corresponding volume discrepancy increased from 11,370 to 13,966 m³ and the discharge discrepancy from 0.542 to 0.603 m³/s. The 37.5 s reference also failed the simultaneous criteria. Neither fine trace is an observation.

On the long run the new explicit step took 0.52% more CPU at 300 s and 1.58% less at 75 s across reversed-order repeats. Each repeated array matched exactly. Coverage of the longer post-launch window is limited to the named active research grid.

## Physics

The isolated block harness resolves a numerical difference in shorter internal steps. The tradeoff shows why smoother local depths alone cannot settle a change to this scheme.

## Prediction

The historical configuration and predictions were unchanged. No improvement against independent measurements was shown.

## Decision

Keep the existing semi-implicit floodplain method. Do not adopt the explicit change for the active gridded alternatives from this evidence.

## Limitations

Historic model levels drive the test. Isolated floodplain replay cannot establish improvement in the coupled system.

## Reproduction

Use the private build from the explicit wave experiment. Run bay_wave_probe.py inputs and then bay_wave_probe.py CASE ARM with aug19 and nov02 using icurr and oct03 using ifresh in the corresponding source replay. Run bay_wave_grid.py build.

Run bay_wave_grid.py CASE short 710 for each date, continuing cached runs as needed. Run bay_wave_grid.py aug19 issue 710 reed45. Finish with bay_wave_review.py aug19/short nov02/short oct03/short aug19/issue/reed45.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the matched seasonal block series and the extended active grid after the full warm-up. Kept the semi-implicit method unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bay-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bay-wave-20261229.json)
