# Horizontal rotation at tide stations and shear in an island wake

Two independent tests use different measurements. The survey estimates forecast a pair of sampled depth averages. The laboratory calculation diagnoses the difference between a lower layer and the measured mean, given that mean throughout the event. The latter cannot demonstrate forecast performance. A velocity sign reversal alone does not measure salt exchange.

## Reproducing the calculations

First restore the [earlier projection and survey study](../bay_projected_tide_20261229/reproduce.md) including all receipt-checked records, the linked wave and current libraries, complete scratch layout, frozen six-site predictions and earlier scores. Keep the same environment, including RESEARCH, ST, the numerical Python packages, g++ and the previous PYTHONPATH. Work in an empty sibling directory called tidal-vector. Copy the scripts and stress.cpp.txt here along with the expected scores.sha256. Use a single BLAS thread. No raw service requests are required after restoring the earlier studies.

```sh
export PYTHONPATH="$RESEARCH/build/projected-tide:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B vector.py
python -B vector.py --follow
python -B column_cases.py build
python -B driver.py check
for s in 4 8
do
  for r in 24 21
  do
    python -B driver.py "$r" "$s"
  done
done
python -B column_cases.py collect
sha256sum -c scores.sha256
```

The build step uses the previous face transport, scoring and balance code. It adds the vertical solver from this study, leaving the frozen originals untouched. Keep the compiler and library versions for byte comparisons. Floating point differences can affect hashes elsewhere. The comparison scripts verify the former controls numerically. Keep assertions enabled.

## Survey records

Use the established primary bins and flood direction. Split velocity into components aligned with and clockwise from that direction. The first coordinate supplies all existing reversal and axial error metrics. Vector error is the root of the average squared length of the two-component error per sampled layer in m/s. An instrument contributes one 14-day RMS to its group average regardless of sample count. Counts are paired instants, including many adjacent samples within the same event. The two group labels distinguish the original 14 surveys from six more recently opened instruments. Both are development sets here.

The joint control fits two tide clocks in each coordinate. One clock uses fitted constituents and the other uses a deterministic solar and lunar approximation. Each blends a low-speed fit into its unweighted forecast near slack. The drag and common options change how a sideways flow contributes to the stress. The shared and depth frames use principal axes from history only. The axis and vector options use the same rotationally invariant tidal products with either separate or shared speed weights. Spin adds one direction rotated by a quarter turn and scaled by signed rotation. Orbit adds the corresponding quadrature. This is a local fitted response and does not infer a spatial velocity gradient.

The second pass rechecks every earlier primary score before comparing tapered variants, the time derivative and a determinant between daily and twice-daily complex tidal components. Here acceleration means the change of fitted velocity with time at a fixed point. The derivative does not include spatial advection. No measured target enters the derivatives. The 37-degree change of coordinates tests covariance of the vector formulations, distinct from scoring against a changed measurement direction. Only the first pass uses altered heading and depth supports.

Files beginning with vector or turn contain the corresponding scores, summaries, condition numbers and threshold sensitivities. In summaries, plain wins and losses5 use the unweighted pair as reference. Use wins_joint and losses_joint to compare with the previous slack calculation. The false count uses the original station definition, a predicted opposing pair when the observation lacks that sign separation. A signed hit also requires the right orientation. Timings use the previous missed-turn penalty in minutes. The inner-bin and heading checks alter the interpretation of the meter. They are not calibration certificates. There is no comparable DSM2 two-component sensor product here.

## Laboratory records

Read the full, common and slab terms as the speeds carrying the 24 levels, separate from the stress at their internal interfaces. Open denotes the undamped mixing length in the full case, damped multiplies that length by the wall factor and nearest changes the distance used in the damped rule. Bulk and slab with damping change only the advection law. Shear is diagnosed before vertical diffusion at each substep. The tridiagonal solve retains the instrument mean by a pressure impulse, no slip at the bed and no surface stress. The energy residual checks kinetic energy change, implicit time dissipation and loss across vertical faces against pressure work in that step. It is not a budget of the entire experimental tank. The first two unmodified molecular controls retain their original solver. Their zero entries for the new energy diagnostics are placeholders.

Use tank-scores for the matched thresholds, tank-turns for both directions in seconds, tank-balance for the force and water budgets, and tank-delta for the change on halving the step. Report the eight-substep solution with four as a sensitivity check. Signed hits in the tank require the observed orientation and the false count includes wrong orientations. Scores are in SI units. The aqueous laboratory data come from the same two UWA records as the prior study. The high-weight image subset and uncertainty in the camera edges remain relevant. Run09 remains sealed.
