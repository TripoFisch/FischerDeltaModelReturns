# Can the Dutch lock test isolate reflection and mixing in the return flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-reflection-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The vertical slice recovers two exchanges in the Dutch tank. Gate timing accounts for a substantial part of the remaining error.

## Question

The Deltares control shows repeated sloshing through a gate after a 2% density step. Is the delivered salt volume plausible after the front returns?

## Method

Compare time series on the 2.40 by 0.40 m domain with 1.20 m on each side. Compute the same integral dyed mass fraction as in figures 15 and 16. Those figures share one control. Predeclare 5 s as the maximum opening disturbance. Compare a zero delay and a 5 s delayed release, without optimizing. Use legible speed extrema, landmarks every 5 s and extraction sensitivity. Repeat on the long-wave native reference, simple exchange approximation and vertical-plane model. Report first return timing, mass and amplitude decay.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

The one control drawn twice reaches about 0.81 of initial dye across the plane at 25 s, returns to 0.26 at 50 s and rises to about 0.72 at 75 s. At 24 cells the slice reached 0.84 at 25 s, dipped to 0.23 and reached 0.76 at 70 s.

At the reported density difference, RMS fraction error on seconds 10–120 was 0.114 for the slice, 0.166 for the exchange box, 0.216 for 96 material cells and 0.411 for flat layers. A material run giving 0.037 used half the reported density contrast and cannot win this comparison.

The five-second delay changed the primary error to 0.074. At 96 cells the error changed from 0.111 to 0.124 without wall friction and from 0.101 to 0.052 with wall friction. The 24-cell undelayed range under the extraction stress was 0.099–0.129.

## Physics

A monotone reservoir cannot return dyed fluid across the gate. The interval between first and second crossing discriminates between transport mechanisms.

## Prediction

The fixed primary improves the undelayed comparison. The source does not resolve opening and density well enough to rank the smaller differences.

## Decision

Use the single undriven control as a reflection test. Keep delayed runs and half-density runs separate.

## Limitations

These errors concern laboratory reconstructions. Uncertain gate kinematics, two-dimensional flow and the simplifying density approximation limit transfer.

The Dutch figures and the Rome and Taiwan tables were read before specifying this experiment. No laboratory value is a modern Bay station. Fixed idealized conditions, two spatial dimensions and no field coefficients fitted. Validate transfer in an independent facility before relying on a result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-reflection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-reflection-20261229.json)
