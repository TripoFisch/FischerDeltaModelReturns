# What does an actual measured flow imply for width?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-hydraulics-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Fixed-gradient conveyance performed worse than the fitted discharge law on the later Woodland sections.

## Question

Can a physically integrated compound section improve on the model's fitted area and width when only discharge is known?

## Method

Use the older field study near-gauge single-section sample, combining repeated sweeps within the same visit by median. Fit strictly before 2020 and compare every common later visit with known offset within 100 m. Include the actual released power-law fitting function with its hinge test. This is a matched refit on historic training data, not a claim about a current live forecast.

Build the earlier nonnegative horizontal strip profile. With signed positive flow and a common surface, sum strip width times local depth to the five-thirds power. Fit one common conveyance multiplier from the median reported ratio. Invert the total to get stage, flowing area and width at a supplied discharge. Compare a three-halves power and a linear coefficient representing depth-independent mean speed. Test shape integration and inversion on synthetic irregular profiles at channel activation, under unit shifts, split strips, zero flow and invalid input.

For context only, include the observed stage in the same section as a separate input. Do not treat the stage-assisted estimate as a discharge-only model. Compare near- and all-offset visits, repeat after removing poor measurements only if six or more earlier and later visits remain. Report extrapolation, withheld disagreement by branch, velocity, flow closure and date-weighted gains without the best visit.

## Measured

Require at least eight positive earlier dates and six later visits across two years. Require both width and area absolute error and velocity log error to improve on the reference, retaining the direction after best-visit removal. Preserve failed alternatives and test a selected candidate on new spatial data only after fixing its inputs.

## Results

The near-gauge comparison refitted the released channel function to 27 earlier visits. Across 24 later visits it missed width by 3.705 m and area by 21.862 square metres on average.

Manning strips missed width by 14.29 m and area by 63.06 square metres. Alternative depth exponents produced width errors of 15.29 and 14.84 m.

Giving the strip profile measured stage reduced width error to 3.48 m and area error to 14.07 square metres. The synthetic tests covered 603 levels and the largest near-site inversion residual was below 1.5 times ten to the minus fourteen.

## Physics

Area changes with elevation. Reconstructing elevation from flow using a single fixed energy gradient introduces another error, particularly when downstream controls vary.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the release law as the flow-only control. Observed-stage results support a separate test with measured downstream head, not a forecast improvement.

## Limitations

A common slope and resistance are equivalent assumptions in this calculation. Each strip is treated as wide and lateral shear is omitted. Surveys from later years were seen in the earlier section question. They are held out of this fit but not unexplored evidence.

Only one later near-gauge visit was rated fair or better. The measured-stage arm uses an extra input unavailable to a discharge-only candidate.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:04:59.834712+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-hydraulics-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-hydraulics-20261230.json)
