# What happens when the passage goes through Sturgeon’s field files?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-storage-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Separate floating point copies of the neutral flow introduce measurable roundoff in nearly balanced exchange.

## Question

Can the exact neutral join preserve signed changes in exchange after the runner reads its ordinary floating point field format?

## Method

Previous geometry and coordinate tests support a return on three passages. Add a second measurement check to the exact water and tracer identities. Use the existing Rust field writer, reader and Python crossing flow function on synthetic endpoints, the corresponding child views and all accepted coordinates. Run the same reversal, gradient, pulse and slack cases. Include a near cancellation to expose artificial exchange. Keep original and readback checks separate.

Compare analytic parent and child flux, the serialized parent interpolation at two fractions separately, and the actual runner’s signed result on the split. Distinguish endpoint rounding from child midpoint rounding. Require the synthetic transport identities already registered for the exact test. Record whether the emitted float format reproduces that tolerance. Also compute a direct absolute bound from the maximum discrepancy at all stored endpoints. For a precision failure evaluate two alternatives. Keep a single stored parent and generate neutral values in double precision on read, or store exact binary synthetic cases with a dyadic node and known linearly compatible values. Neither control hides the unmodified writer result.

## Measured

Require the balance plan’s original tolerance for exact identities. A separate machine-resolution diagnostic must never be mistaken for exact conservation. Current deployment is excluded.

## Results

Four of seven synthetic fields passed the original absolute threshold after storage. Reversing flow, unequal end flows and nearly balanced exchange showed failures.

The gradient case reached 5.19 × 10⁻⁸ m³/s net error. Keeping the rounded parent field and calculating the neutral value in double precision recovered the parent within 3.34 × 10⁻¹⁶ m³/s. The dyadic cases were exact.

## Physics

Absolute errors are small, but differencing nearly equal quantities can erase their sign or magnitude.

## Prediction

The failures characterize numerical serialization rather than observed station performance.

## Decision

Avoid a separate rounded midpoint for conservation-sensitive work. Preserve parent references and report both errors.

## Limitations

This tests crossing flow in the production interface, with synthetic channel records. Even perfect bookkeeping does not validate the local current or guarantee the performance of split hydraulic elements.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Avoid a separate rounded midpoint for conservation-sensitive work. Preserve parent references and report both errors.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-storage-20261229.json)
