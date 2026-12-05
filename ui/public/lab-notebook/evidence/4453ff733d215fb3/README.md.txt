# Independent E3 numerical audit

The independent audit passed; **E3 remains rejected by its original physical gates**. Across all 1,345 declared times and both coefficient precision modes, 48,421 scalar comparisons agree with the retained producer results. The largest absolute discrepancy is 2.562e-9. There are no gate disagreements: the 35 points failing the gradient or tangential-jump requirements remain failures.

This is an arithmetic and implementation cross-check on reused development data, not an observation comparison, forecast validation, or permission to promote E3.

## Independent method

`audit.py` imports neither the candidate method nor its diagnostics. It solves each triangle's two-by-two system for the streamfunction gradient and integrates the quadratic P1-depth times P1-velocity edge flux with two-point Gaussian quadrature. It reconstructs the actual float32 high/low coefficient sums, widens both time endpoints, and checks all hourly and quarter-hour points against the actual serialized geometry.

The checks cover cell, shared-edge, land, open-boundary and total added flux; sampled speed, exact within-cell gradient extrema, interior tangential jumps; and the producer's absolute continuity diagnostics. The gauge-invariant energy stationarity check is independent and diagnostic, with no outcome-selected acceptance threshold. All input and producer source hashes are verified before arithmetic is compared.

Maximum independently calculated absolute residuals are 1.46e-11 m³/s per cell, 8.01e-11 m³/s at the Bay join, 9.10e-13 m³/s at land, 1.82e-11 m³/s across internal edges, and 4.19e-11 m³/s globally. These are **added-field** conservation checks; they do not remove or excuse the baseline's continuity errors. Native file decoding and point-sampler parity are separate checks.

## Evidence and execution

- [Unmodified numerical receipt](evidence/independent-audit.json)
- [Execution and resource receipt](evidence/execution.json)
- [Artifact hashes](evidence/manifest.json)
- [Executed independent source](audit.py) and [three analytic tests](test_audit.py)

The audit completed on 2026-12-05 at 08:07:40 UTC with exit status 0, 7.849317 CPU seconds, and 337,940,480 bytes peak cgroup memory. Its research service had one CPU, 2 GiB RAM, zero swap, a five-minute start timeout and private networking. The queue worker and weather service were not changed. The local waiting SSH client was interrupted only after the oneshot process had exited successfully; `RemainAfterExit=yes` had left the waiting client open. This was not a model-process failure.

Three small analytic tests passed before the remote audit. Source and receipt bytes are retained unchanged after execution, including the original receipt's compact wording.

Reproduce on the archived compute inputs:

```bash
/home/fdmr/venv/bin/python tools/validation/coastal_flux_e3_audit/audit.py \
  --input-root /srv/fdmr-compute/research/coastal-currents-20261204h \
  --result-root /srv/fdmr-compute/research/coastal-conservation-20261204i/full-i1-results \
  --source-root /srv/fdmr-compute/research/coastal-conservation-20261204i/native-i6 \
  --output /path/to/new-independent-audit
```

The complete coefficient and source inputs remain in the research archive; their exact hashes are recorded in the receipt. This small public evidence set does not duplicate the entire field archive.
