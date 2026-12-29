# Replaying the depth and launch tests

## Public verification

Use Python 3.11 or later from this directory to run `python quickcheck.py`. It needs only the standard library. It verifies all 15 manifests, the 23,622 paired section checks, the strict-budget flags in both methods, the transfer failure of the compact basis and every retained profile decision. The original console results and dependency versions are in [checks.txt](checks.txt). The unmodified published reports are required for this check. Lines in repository files are normalized to LF.

## Numerical replay on the compute guest

Start from Sturgeon 2.1.3. Use the source versions in [sources.json](sources.json) and the Python packages and BLAS limits of the [preceding passage study](../bay_passage_20261229/reproduce.md). Do not run this in the source directory. Make a new directory named `bay_impedance_20261229`. Copy only the Python files, registered plan Markdown files and SHA-256 manifests to it with LF line endings. Keep the registered originals read only. Set these environment variables in the scratch session.

- `PASSAGE` points at the published `bay_passage_20261229` directory. Its interfaces.json hash is verified.
- `PASSWORK` points at a private directory named `passage` with `lab/interface_original.npz`, `lab/interface_sleeve.npz` and `lab/interface_full.npz` from that study. Their individual hashes are verified. The passage guide describes their origin. These files are separate from the compact edge witnesses.
- `ST` points at a fresh private working directory named `impedance` with no lab directory yet.
- Add the repository python directory and the bay_fvcom_20261229, bay_passage_20261229 and scratch script directories to `PYTHONPATH`. Keep native math libraries at one thread. The original run used one CPU with a 3 GiB limit. No network access is needed.

Run `python replay.py --new-scratch`. The driver follows the exact order below. Its input guard checks non-generated source hashes, refuses existing results or lab output and updates only the copy's derived-file identities to account for different wall times. It leaves all decision criteria intact.

1. wave_fields.py generates the mild tide. pressure_audit.py computes all pressure-space comparisons and fixes the model for challenge.py. Run the latter in the order original, sleeve and full. The three forcing reports share their corresponding reserve manifest identities.
2. whole_batch.py runs the paired AB and BA checks. audit_width.py recomputes the stored endpoint sums. witness.py writes compact private copies and independently checks the same rejected row and contact numbers.
3. Run profile_audit.py first with trial and then challenge. Follow with shape_controls.py, inner_control.py, turn_control.py and launch.py. Each profile study retains the failed alternatives. The 80-division slope check is conditional on the original direction and gradient tests. The stronger original-grid joint profile failed direction and stopped after the 40-division lattice. The later launch test did not reopen that rule.
4. Compare compact decisions with quickcheck.py. Timings, file hashes containing timings, floating-point rounding and sparse solver order can differ across platforms. Compare the physical diagnostics and note any changed classifications. The original and replay ledgers are separate.

## Compact archive

The private file `impedance-research-archive.tar.gz` has SHA-256 `7698ba6a333da6da4124c1a1b26e1695a75afdde61246c5a9a77e770b6797131`. [Member hashes](bundle.json) and [the verified miss locations](evidence.json) are public. Each non-object NPZ stores the 42 source edges, normals including lengths, endpoint water depths and corrected velocities, owning contact, times and the 31 prescribed discharges. Read with `allow_pickle=False`. The large full-field intermediate arrays can be reconstructed from the passage inputs. They are excluded from the archive.
