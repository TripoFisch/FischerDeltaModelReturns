# Does the river receive water a drying floodplain cannot give?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-return-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A drying floodplain sometimes supplied less water than the river counted. Solving the river again with the actual exchanges eliminated all 86 mismatches in 104 synthetic tests.

## Question

Do actual transfers through the openings match what the network credits to the river as the wet edge retreats?

## Method

Drive the native network with tides and faster stage changes. Compare both solve paths and a storage bound with a feedback method that settles on delivered water.

## Measured

Track each opening, cell storage, channel and basin volume, and the implied transfer of a uniform dissolved marker at each step.

## Results

When a shallow basin drained beside a deeper one, its storage fell by 201.84 m³ while the river counted 402.48 m³. The new two-basin regression failed before the correction and passed afterward.

The river and the grid disagreed in 24 of 104 cases. The earlier calculation had 86 individual mismatches. A simple limit based on total initial storage left 82. Feeding the actual transfers back to the river removed all of them. Both implementations agreed over 25,116 steps each per method.

The largest difference fell from 587.13 m³ to less than one trillionth of a cubic metre. All 80 unaffected cases kept their original results. The solve used 0.21% more Newton iterations across the suite.

The native math suite passed 147 standard tests and 206 with all features, with three exporters skipped. A rebuilt Python extension passed 512 broader regression tests.

## Physics

A shallow cell can only release the water available at that moment. When any opening falls short, the river now takes the actual transfers for that basin and solves the other levels and flows again. The basin keeps one consistent water path.

## Prediction

Improved accounting does not establish better forecasts. A uniform dissolved marker has the same numerical balance. Concentration gradients and salt transport still need separate verification.

## Decision

Keep the feedback repair and two-basin regression in the local candidate. Reject the bound based on total initial water.

## Limitations

Synthetic outside levels only. The 5 s comparison is another calculation. There are no field observations or protected dates in this study.

Once a basin becomes constrained, its response to the revised river level waits until the next step. The largest errors occurred in a deliberately rapid one-hour rise and fall.

## Reproduction

Run the paired checks described in the guide. The optional rebuild compiles the actual network modules with the same synthetic driver in isolated folders.

## Record history

- 2026-12-30 · Registered before evaluating the coupled trials.
- 2026-12-30 · Keep the feedback repair and two-basin regression in the local candidate. Reject the bound based on total initial water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-return-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-return-20261230.json)
