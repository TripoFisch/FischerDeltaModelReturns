# Can a travel-time response reproduce the measured-volume reservoir calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-kernel-20261229.html) · Heat loss and recovery at the Afterbay · 2026-12-29 · completed

The physical water-age calculation recovered the earlier time-stepping solution as the steps shortened.

## Question

Is the contribution from different water ages equivalent to the earlier serial-basin heat budget when flow is fixed?

## Method

Derive the kernel for a unit atmospheric change using the probability a released parcel was still in the reservoir at each earlier lag. Use a mixed volume and two successive mixed volumes with one third of storage in the first pool. Integrate triangular daily weights, confirm the constant-input limit and compare the continuous formulation with increasingly fine numerical steps.

## Measured

Require nonnegative individual weights, causal support, analytic mass checks and convergence of the earlier reservoir balance toward the equivalent continuous result.

## Results

For seven lifetime distributions and seven flow rates, steady gain differed from the analytic limit by at most 3.47 × 10⁻¹⁶. Every daily weight was nonnegative.

The two-basin discrepancy declined from 0.0816°C with eight steps per day to 0.00518°C with 128. The unsupported, sign and timing checks passed.

## Physics

The two approaches describe the same linear release response for fixed flow.

## Prediction

The numerical check does not establish the true travel time or flow path.

## Decision

Keep the age calculation for physical comparisons.

## Limitations

Historical extension of the six earlier seasonal comparisons. Only weather information, branch temperatures, release and storage data known at forecast issue are available to the test. Dates and lower Feather outcomes have appeared in earlier work. No fresh dates, 2025, fitted reach constants or production changes. Release age, flow path and heat fluxes remain hypotheses.

The water-age response is exact only for the idealized constant flow and heat flux. Each thermal threshold indicates modeled habitat conditions. No fish or exposure response is inferred.

## Reproduction

Use python -B verify_final.py public to check the evidence. Follow reproduce.md for numerical calculations against the previous seasonal archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-kernel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-recovery-kernel-20261229.json)
