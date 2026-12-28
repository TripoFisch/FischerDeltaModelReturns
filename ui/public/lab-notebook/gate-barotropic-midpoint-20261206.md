# Fixed-coefficient midpoint: stable energy, persistent phase error

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-barotropic-midpoint-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

A separate manufactured midpoint graph preserves one energy metric on changing clocks and closes explicit boundary work. Time error refines at second order, while coarse-clock state errors remain large. No native solver or forecast changes.

## Question

Can a common-energy pressure/continuity update remove the linear changing-step growth mechanism while retaining honest accuracy and boundary-work checks?

## Method

Freeze fixed positive storage, face area and distance; derive the weighted-skew operator and SPD midpoint solve before outcomes. Keep the prototype separate from native Layered Gate.

Reuse all seven prior early native step sequences and one separate terminal segment with fresh linear mode-27 states. Compare exact common-clock mathematical kick/drift and midpoint.

Freeze nine phase-refinement cases, nonuniform geometry and its orientation reversal, finite storage columns, a null mode, prescribed boundary/source work and the independent hω=[1,1.9] oscillator.

Audit raw per-step water, momentum, solve and energy/work identities independently from edge endpoints. Compare the implementation with an unchanged pre-outcome reviewer oracle.

## Measured

All 30 graph cases and the separate oscillator complete and pass the declared accounting, algebra and refinement checks. These checks do not certify nonlinear or field accuracy.

Nine analytic/refusal/tamper tests pass. A pre-execution ownership failure and both JSON serialization failures are retained; numerical cases ran once.

All 92 raw result files retain compute-source hashes. Public fragments restore the full archive and rerun the independent audit offline.

## Results

Across 22 midpoint graph cases, maximum local/global water residuals are 3.50e-12/2.59e-10 m³, momentum residual 1.36e-17 m/s, and cumulative energy/work discrepancy 1.58e-13 m⁵/s². Energy metric units are physical energy divided by constant density.

On the retained coupled30 clock, the mathematical kick/drift baseline reaches 2.22e16 times initial energy and first reaches nonpositive physical depth at 7538.772 s. Later baseline states remain recorded as nonphysical. Midpoint has no accepted nonpositive-depth state.

Midpoint retained-clock final relative weighted state errors remain 0.286–1.979 against the exact semidiscrete reference. Stable energy does not establish an accurate trajectory.

All six frozen phase-refinement ratios lie between 3.965 and 3.9998. At the finest step, mode 3/11/15 semidiscrete phase errors are 0.000608/0.017059/0.024511 radians; substantial continuum spatial-dispersion errors remain.

The prescribed-work control closes its signed external water ledger and discrete quadrature work identity. Independent pre-outcome modal and one-port formulas agree with implementation to rounding error.

## Physics

With fixed positive coefficients, midpoint preserves the same quadratic energy metric for every positive timestep. Composing different steps therefore avoids the linear amplification caused by products of individually stable kick/drift maps.

## Prediction

No observations, regional forecasts, native coupled trajectories or real basin parameters were scored.

## Decision

Retain a standalone manufactured stability component and its accuracy limits. Do not promote it to native Layered Gate; no passive tracer extension was run.

## Limitations

The proof assumes fixed positive storage, cross sections and face distances. It does not extend automatically to depth-dependent geometry, nonlinear momentum, stratification, wind, friction, entrainment or wet/dry limiting.

The coarse retained-clock trajectory errors are large despite conserved energy. A larger stability region does not remove phase or spatial-dispersion error.

Prescribed forcing work is a discrete midpoint quadrature identity, not proof of exact continuous forcing response. Finite columns are manufactured internal graph nodes, not real Bay/coast basins.

Candidate nonpositive depth is refused without clipping; no general positivity theorem is asserted. Native solver defaults and scalar transport are unchanged.

## Reproduction

Download every linked package file with the relative path listed in manifest.json; browser-served Python text copies must be restored to their original .py names.

Run python tools/validation/gate_barotropic_midpoint/reproduce.py --output NEW_DIRECTORY to verify every byte, restore all 92 raw results, rerun the independent audit and reproduce the oracle comparison.

Run python -m unittest discover -s tools/validation/gate_barotropic_midpoint -p test*.py -v. NumPy and SciPy are required; no native binding or network is used.

## Record history

- 2026-12-06 · Root approved the exact stage-1 plan before outcomes. The executed source and clock inputs were frozen at 09:34:47 UTC. Later auditor edits converted NumPy boolean flags for JSON only; all original source, raw results and failed attempts are retained.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-barotropic-midpoint-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-barotropic-midpoint-20261206.json)
