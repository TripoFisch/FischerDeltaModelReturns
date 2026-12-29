# Reproduce the Bay–Delta transport checks

## Compact checks

From this directory with Python 3.11 or later, run `python quickcheck.py`. Only the standard library and the published reports and locks are needed. It checks the original source locks with normalized LF line endings, the discharge, velocity and calendar screens, old and new timing positions, parcel counts, state and return ledgers. Compare [checks.txt](checks.txt) and [sources.json](sources.json). Keep comparison targets, failed alternatives and all seventeen plans.

An initial full cold replay reproduced eleven outputs before a 300-second job limit stopped the process. The [complete second replay](replay.txt) reproduced all fifteen JSON reports and the full-context diagnostic diff byte for byte in 317 seconds including compact checks, with a peak of 470 MB. One development wrapper, [native.py](native.py), retains its original pre-registered hash and single unwrapped dictionary literal. All Python files passed linting. The formatter check excluded that immutable wrapper. During preparation of the compact checker, an incorrect ledger index in the audit was corrected to read the mass column. No trial output or criterion changed.

## What is frozen

Use the source snapshot identified by the Rust file hashes in [roundtrip.json](roundtrip.json) and the study input index. A newer release with similar functions is a different calculation. Use the exact model data archive named in [interfaces.json](interfaces.json) and the geometry donors in [the earlier replay guide](../bay_berms_20261229/reproduce.md). New aerial retrievals, 2025 data and contemporary gauge feeds have no role here.

The development extract must be available as `$RESEARCH/input/extract.zip`. Its bytes are authenticated before reading only the time, area, upstream and downstream flow, element descriptions and time-window metadata for the model checks. DWR centerlines, the previously processed 2021 mesh and the frozen hydraulic inventory are needed to reconstruct assignments in the earlier study. The small registered [private archive](bundle.json) retains the exact three interface arrays and all native trajectory tables. The larger reproducible velocity fields remain scratch files.

## Full offline replay

Use the dependency environment from the earlier replay guide plus the repository's native extension and locally cached Cargo packages. The study ran on Linux with the toolchain in [roundtrip.json](roundtrip.json). Use LF source files, one CPU, 3 GiB and a private disposable output area. The mounted model input is read-only.

```sh
# Set ROOT to the verified model checkout and RESEARCH to the separate guest work tree.
# POOL identifies the read-only frozen hydraulic archive used by the berms study.
export VAL="$ROOT/tools/validation"
export ST="$RESEARCH/build/passage" SS="$VAL/bay_passage_20261229"
export BERMS="$VAL/bay_berms_20261229" SOUTH="$RESEARCH/build/berms"
export MC="$RESEARCH/build/montezuma" MONT="$VAL/bay_montezuma_20261229" TR="$VAL"
export PRISM="$VAL/bay_prism_20261229" ATLAS="$RESEARCH/build/prism"
export INTERTIDAL="$VAL/bay_intertidal_20261229" FLATS="$RESEARCH/build/intertidal"
export RIMS="$VAL/bay_rims_20261229" NAIP="$RESEARCH/build/rims"
export BAYMESH="$VAL/bay_fvcom_20261229" FV="$RESEARCH/build/bayfvcom"
export PYTHONPATH="$SS:$BERMS:$RIMS:$BAYMESH:$MONT:$INTERTIDAL:$PRISM:$ROOT/python:$VAL:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export CARGO_NET_OFFLINE=true PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ST/lab"
cd "$SS"
python reproduce.py
```

[The replay driver](reproduce.py) uses a fresh temporary folder under the study scratch area. It copies the immutable plans, source and locks only, regenerates every report in dependency order and checks byte identity. It selects the old coastal donor’s `history.py` on the geometry step and this study’s independent test on the final step. Exact binary reproducibility presumes matching toolchain, libraries, compression and platform. A mismatch stops the run. Preserve that difference before considering a new lock.

* [december.py](december.py) calls [map_name.py](map_name.py) and [mouth_grid.py](mouth_grid.py). A first attempt asked for a nonexistent ownership manifest. The correct manifest is `map.sha256`. A second preflight stopped because the time array extends into January. The validated entry point applies the original archive digest, history cutoff and December guard before reading field statistics.
* [normal.py](normal.py) produces the native correction controls. [pin.py](pin.py), [stream.py](stream.py), [depth.py](depth.py) and [split.py](split.py) use only the development fields. [remaining.py](remaining.py) computes the reserved hourly extension. [interface_entry.py](interface_entry.py) revisits all hourly states. [cadence.py](cadence.py) checks intermediate times.
* [native.py](native.py) starts the Rust regional trial from [regional.rs](regional.rs) through [literal.py](literal.py) and [regional.py](regional.py). The immutable initial attempt contains a parser-rejected exponent. The literal-only rebuild then stopped at an assumption that all approaches fit the first 15 seconds. The runnable wrapper substitutes only the literal and a 300-second preflight bound, before the current ramp. It checks the actual approach via a separate ray solve. Neither adjustment changes any result threshold.
* [timing.py](timing.py) and [handoff.inc](handoff.inc) record events separately. [clock_order.py](clock_order.py) audits the two strict arithmetic discrepancies. [backdate.py](backdate.py) reproduces the old trace before applying a timing change in a temporary workspace. [history.py](history.py) inserts the separate [native regression](history.inc) in fresh copies and checks recurrences with matched histories.

## Exact diagnostic diff

[entry-time.patch.txt](entry-time.patch.txt) contains only the proposed regional and mesh changes. It excludes test instrumentation. The original three-line-context diff recorded in [history.json](history.json) includes a single space on an empty context line, so the published diff uses two lines of surrounding context. The same old and new source hashes apply to both. [verify_patch.py](verify_patch.py) verifies each in its own source copy using GNU patch with zero fuzz and both complete postimage hashes. Run that check in a disposable study copy, since it will regenerate the original full-context attachment beside the published one. No source under the repository root is rewritten.

| File under crates/fdmr-compute/src | Original SHA-256 | Trial SHA-256 |
|---|---|---|
| region.rs | `f1c334480bdda8ec32daf240a4db257ba0caf6097bb4b57db22665566a904d53` | `ba5bf1e3f929f5107b9afd45d898bfef87223af64bab54ae857276f5993ee710` |
| mesh/mod.rs | `d2a26e294e4c746579fbe4079ead38781aced58402ac6e4b3355ebe3b2485ce4` | `9ed4435741993b6137f7afe822ba31844695a3c1b87d2af6f15d09f7538defae` |

The diagnostic replay neither installs a package nor promotes a model decision. The original five-minute travel bias remains in both copies.
