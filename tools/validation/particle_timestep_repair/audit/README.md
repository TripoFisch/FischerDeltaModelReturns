# Independent replay audit

`review.py` independently reads the raw replay logs and uses Python's standard
library (`math`, `statistics`, `json`) to recompute the results. It imports no
producer scoring functions and does not rerun the native model. The source and
result hashes are recorded in each audit receipt.

The checks cover complete hourly and absolute-time support, finite nonnegative
mass components, full regional and per-reach mass closure, cumulative exit/return
ordering, storage inventories, unique persistent tags and exact snapshot times.
They also recompute all reported case panels, paired and timestep differences,
three-seed mean differences, retained failure screens, mesh centroids, x/y
quantiles, covariances and tag-paired two-dimensional distances.

Spatial evidence is checked even when all fraction screens pass. A coincident
zero-diffusion cloud can have zero covariance while its centroid is far from
another run's centroid; these are separate metrics. Empty mesh support remains
missing (`null`), never zero separation. Common wet hours and unmatched tags are
checked explicitly. Same-seed stochastic tag differences remain diagnostics,
not environmental uncertainty intervals or paired physical trajectories.

## Compute-side audit

```text
python review.py STUDY_ROOT compute-review.json --scores STUDY_ROOT/all-scores/results.json
```

This verifies the current forcing files and native executable hashes against
the recorded receipts, verifies complete output and specification hashes, and
then performs the raw-score audit. Repeated baseline identity replays must have
identical raw rows and remain separate from unique scientific cases.

## Public-only reproduction

Download the experiment's public `manifest.json`, `results.json`,
`integrity-check.json`, all `replay-evidence-NN.tar.gz` files, and the other
artifacts named by that manifest into one directory. Then run:

```text
python review.py PUBLIC_EVIDENCE public-review.json --public --work NEW_EMPTY_DIRECTORY
```

Python 3.12 or newer is required; no NumPy, native engine or forcing archive is
needed. The destination directory must not already exist. Every archive member
and artifact is hash checked, non-regular or escaping archive members are
rejected, and compact specifications are reconstructed into the exact original
serialized bytes before their hashes are checked. Original execution receipts
bind the reconstructed specifications and raw outputs to their recorded cases.

Public mode compares forcing-hash declarations but cannot re-read forcing or
native binaries that remain on compute. Its receipt explicitly reports
`field_files_checked=0` and `native_files_hashed=false`. Reproducing score
arithmetic does not independently validate the model's currents or an observed
spill, and does not turn these reused dates into a new forecast holdout.

`public-review.json` records the successful public-only reproduction of all
176 scientific cases and six identity repeats, with the same 60,288 ledgers
and 31,786 scalar comparisons as the compute audit. The initial seven-archive
audit consumed 10.305 CPU seconds and approximately 1 GiB peak memory under
the same one-CPU, 2-GiB, zero-swap limit; its receipt is retained as
`initial-public-review.json`. The final ten-archive package was independently
audited again locally after splitting files to meet the notebook's existing
8,000,000-byte artifact limit. All 700 payload path/hash/size mappings and the
score hash remained identical; the largest artifact is 6,144,838 bytes. No
model or score rerun was involved. `manifest.json` binds the audit sources and
receipts to the final public experiment manifest and score file by SHA-256.

## Retained operational failure

The first read-only audit launched as `fdmr` could not read an older control
forcing file owned by another account. It stopped before scoring. The same
audit was then run as root under the same 1-CPU/2-GiB/zero-swap limits. No source,
forcing, permissions or model settings were changed. Initial and baseline-only
audit outputs remain on compute under `storage-tests/`; final receipts are the
ones relevant to the complete experiment.

## Final compute audit

`compute-review.json` records a successful independent audit of all 176 unique
scientific cases plus six repeated baseline identity checks: 60,288 hourly
ledgers and 31,786 independently recomputed comparison scalars. All 105 forcing
files and recorded native executable hashes were checked. The maximum mass
closure error was zero. The largest scalar rounding difference was
1.49e-8 in covariance calculations, within the declared 1e-12 relative tolerance.
This audit consumed 8.650 CPU seconds and approximately 901.3 MB peak memory
under a one-CPU, 2-GiB, zero-swap limit.

The shoreline-only attribution reproduces the combined repair's Chipps result;
the storage-only attribution reproduces the baseline. Richmond's advection
30-versus-15-second comparison is identical in all four branches: about
8.036 percentage points in outside-Gate inventory and 4,219 m in mean Bay
centroid separation. Its near-zero covariance difference does not remove that
centroid error. These are numerical differences, not errors against observed
dye or evidence of better real-world prediction.

## Frozen forcing path audit

The strengthened producer scorer initially stopped because an older manifest
named files through directory aliases while its actual frozen specifications
already used resolved paths. `check_forcing.py` and `forcing-identity.json`
independently checked all 182 case bindings, unchanged original mesh
specifications, all 105 current forcing files and the complete identical field
maps across cohorts. All 30 declared mesh/day aliases resolve to their exact
runtime files; both paths have identical bytes matching the original hashes.
No forcing mutation was detected. The correction binds exact mesh ID/day pairs
bijectively and checks both file hashes, preserving the original-spec checks.

```text
python check_forcing.py STUDY_ROOT PRIOR_COASTAL_STUDY forcing-identity.json
```

This separate read-only check consumed 2.174 CPU seconds and approximately
31.1 MB peak memory under the same limits. It requires the original forcing
files and original study receipt and is not a public-only score reproduction.
