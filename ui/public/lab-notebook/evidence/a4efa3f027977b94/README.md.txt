# Coastal dye baseline and conditional paired protocol

This control-only study prepares a reproducible future coastal comparison. It
does not implement or admit a new carrier. Read [RESULTS.md](RESULTS.md), the
frozen [plan](plan.json), the pre-run [support contract](diagnostic-plan.json)
and [release-origin amendment](origin-amendment.json).

## Reproduce the public evidence

Python 3.11+ and the standard library are sufficient. Download every
`evidence/controls-*.tar.gz` archive, `evidence/manifest.json` and
`evidence/public-reproduction.json`. Check each archive's SHA-256 and byte size
against the manifest, then extract all six archives into the same empty
directory. Paths in those archives are relative and must stay under that
directory. The largest archive is under 3 MB; each is below the public notebook's
8,000,000-byte limit.

From the repository, an example extraction and verification is:

```python
import hashlib, json, pathlib, tarfile
study = pathlib.Path('tools/validation/coastal_join_dye')
evidence = study / 'evidence'
output = pathlib.Path('coastal-dye-public-reproduction')
output.mkdir(exist_ok=False)
manifest = json.loads((evidence / 'manifest.json').read_text())
for item in manifest['artifacts']:
    path = evidence / item['file']
    assert path.stat().st_size == item['bytes']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
    with tarfile.open(path) as archive:
        archive.extractall(output, filter='data')
```

```sh
python coastal-dye-public-reproduction/reproduce.py coastal-dye-public-reproduction tools/validation/coastal_join_dye/evidence/manifest.json reproduced.json
```

This checks every payload hash, exact old/new output parity, source/specification
identities, all mass ledgers, supported-state counts, terminal fate reconciliation,
per-tag exposure sums and the exact published summary. It reads no network or
external forcing. `summarize.py EXTRACTED OUTPUT.json` separately regenerates the
descriptive result table. Website Python source downloads have a `.txt` suffix;
save as `.py` before execution, or use the original names inside the archives.

The public reproduction receipt reports 5,552 counted checks over136 payload files
and 2,688 hourly records. “Checks” is an implementation count, not a claim of that
many independent scientific tests. The support module's three analytical Rust
tests and their build log are also retained.

## Rerun the native controls

`run_baseline.py` creates a new directory, verifies the audited source manifest,
adds only the declared diagnostic module to a research harness, compiles into
an isolated target and executes the eight frozen cases. It preserves the
original data and rejects any parity, source identity or mass-budget failure.

```sh
python run_baseline.py --prior /path/to/particle-timestep-20261205j --audited /path/to/particle-adaptive-audit-20261205k/final-contract2 --out /new/isolated/output --resource-wrapper native_resource.py
```

This full native rerun additionally requires Rust and the 105 frozen forcing
files on compute, byte-bound in the receipts. Those environmental input files
are not duplicated in the public bundle. Compiler/cache paths in the frozen
runner reflect the compute setup; adapt operational paths transparently when
using another host and retain its execution receipt. Run under the authorized
2 CPU / 5 GiB / swap 0 limit within `fdmr-research-hour.slice`; do not run production
updates or unbounded jobs to reproduce this experiment.

## Output meaning

- `dye_support.inside_supported` / `outside_supported`: active tagged water
  parcels on the supported side of the physical Gate mask, including the fixed
  interior networks as inside and the coastal mesh as outside.
- `censored_terminal`: a known tag no longer active in modeled water. The
  separate mass-fate ledger distinguishes diversion, export and model exterior.
  `unknown_unseen` means no visit record exists. Neither fabricates a crossing.
- `first_detected_exit` / `first_detected_return`: unique tagged sampled events;
  gross crossings count repeats. First-return inference requires a prior
  detected supported exit.
- `*.support.json`: all tagged first-event sample windows and left-endpoint
  sampled occupation. These are approximate exposure statistics, not exact
  continuous residence or observed flushing probabilities.
- Legacy `golden_gate` fields remain unchanged for historical parity. Mesh
  arrays retain declared order Bay/coast and networks delta/canals; the runner
  explicitly checks those identities before positional access.

The comparison protocol is frozen; candidate execution remains disabled until
the parent confirms physical and radar eligibility and an exact native sampler
receipt. Any future same-binary paired cohort needs a dated execution amendment,
unchanged masks/fields/releases, all outcomes and no fitted flushing target.
