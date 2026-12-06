# Bay current diagnosis

Read [RESULTS.md](RESULTS.md) for conclusions and [basis-followup.md](basis-followup.md)
for the unimplemented vector-coordinate repair scope. No production field,
coefficient, primary score mask or forecast method changes in this study.

The frozen plans precede each stage: `plan.json` (descriptive error decomposition),
`native-hours-plan.json` (fixed 24 native source hours), `radar-500m-plan.json`
(separate validated 500 m observation cohort and native-grid extension), and
`speed-support-plan.json` (post-outcome availability diagnostic, explicitly unable
to admit a correction). The companion `radar_gate_resolution` study owns the raw
radar acquisition, historical QC metadata and failed coordinate request.

## Public arithmetic reproduction

Download `evidence/manifest.json` and every `bay-diagnosis-*.tar.gz` listed in it.
Check their SHA-256 values and extract all parts into one empty directory. Each
archive contains disjoint relative paths. Then, with Python, NumPy and h5py:

```
python extracted/source/reproduce.py extracted --output reproduction.json
```

No original model server, source credentials or original full forcing is needed.
The packet contains every 500 m pair and score, the unchanged legacy 2 km pairs needed
for harmonic reproduction, selected native layers/depths, operator values, all
support masks and executed methods. Native byte-range downloads and full coarse
cache parity are retained as executed, source-bound receipts; this offline check
does not re-download or independently verify their full files. The independent
500 m review separately reconstructs every paired source vector and Gate flag from
the frozen original fields and verifies 10,836 direct numerical metrics/counts.

The source raw blocks stay under the compute study's `acquire-r2/raw/`, original
native layer arrays under `acquire-r2/native/`, and the full response URLs/hashes
in the public acquisition receipt. The failed pre-request wrapper and pre-score
permissions attempt remain recorded; no failed results are substituted for
successful runs. All public downloads are below 8,000,000 bytes.

## Repository manufactured checks

```
python -m unittest tools.validation.bay_current_diagnosis.test_diagnosis -v
```

These check exact bias/tidal decompositions with missing clocks, containment
without extrapolation, physical layer overlap including an unresolved thick first
layer, and the distinction between vector error and speed error. Research work
uses the bounded `fdmr-research-hour.slice` (this lane: 2 CPUs / 6 GiB, numerical threads 1,
zero swap), not the production runner or CFD allocation.

After the experiment, current repository helpers were formatted for readability
and unused imports were removed. Their mathematical syntax trees are unchanged
apart from those imports. Executed source bytes and all evidence archives remain
frozen; the current reproducer was rerun against the same extracted packet.
