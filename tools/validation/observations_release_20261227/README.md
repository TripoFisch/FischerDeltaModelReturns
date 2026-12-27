# Delivering the fish, temperature and river experiments

All 39 new records reached the [public notebook](https://tripofisch.com/sturgeon/lab-notebook/).
All 338 older records and their evidence stayed intact. This is
a delivery check for Sturgeon 2.1.1. No change to forecasts,
fishing rules or the model's regional settings.

## What reached the public site?

We registered the [plan](protocol.md) before staging on December 27,
2026 UTC. We compared [the previous release](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/cbefe667bea525a1cdcd551303cfdfd1941287a6)
and [the tested revision](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/c0992092dba56e9cf40cfc0ba4414fa82eaa43da).
The changes involved documentation, research and test files, the
reference index and the static notebook. All four [repository checks](https://github.com/TripoFisch/FischerDeltaModelReturns/actions/runs/52117777385)
passed before activation. The regional forecast and fish rules were
unchanged.

The previous public release predated both [archived import edits](../thermal_reproduction_20261227/README.md).
They required no changes to previously published links. The complete
older file set of 3,152 was retained in the new 3,404-file notebook.
All older files other than HTML pages and the manifest matched
byte for byte. The pages now carry navigation for 377 entries.

## What failed and how did we check it?

The first combined regression run on the runner had five Pompton
test setup errors. They occurred only with a particular test order.
We [reproduced the import issue](../runner_imports_20261227/README.md)
and checked the unmodified staged source in separate Python processes.
All 331 other checks, two Pompton checks and five flow checks passed.
The three separate Pompton replay commands, schedule and contract
verification passed. The local notebook and science tests passed
172 checks. Eight JavaScript notebook checks and 7,531 documentation
links passed. The fixture repair belongs to a later test revision.

The isolated viewer build used scratch storage for dependencies and
output. Source verification covered 17,029 files and the built viewer
covered 3,577 files. All 131 regional files and all WebAssembly
binaries matched the prior release. Both deployment locks protected
the switch. The binding versions and schedule were rechecked.
The previous runner, app and two earlier rollback sets were verified.
No experiment ran against the live database during the switch.

| Check | Verified value |
| --- | --- |
| Viewer UTC | 20261227T135812Z |
| Viewer manifest SHA-256 | `8a7e22bc935bf265fde5f8a2df52fffd291e695755a0e04335012c8a45d8ee38` |
| Public notebook UTC | 20261227T140049Z |
| Notebook manifest SHA-256 | `6fef0456ecd4250a0d161b4079663a51eb8102db1a405d6ba4322af2f1a6caf8` |
| Prior notebook UTC | 20261227T112650Z |

The separate notebook publication reused 2,811 files and copied 592,
plus the manifest. A public check verified the manifest, 84 pages
and records including two older studies, and 179 evidence files
totaling 24,730,155 bytes. The website report was [checked separately](../observations_cards_20261227/README.md).

## Browser checks

[Chrome](chrome.json) and [Edge](msedge.json) each opened the reviews
and fishing pages in all nine regions. The Bay–Delta loaded Sturgeon's
own Delta inputs. The Rhine–Meuse had no fishing report. Each browser
matched 144 fish rows, including 45 positive scores, 60 protected
entries, 21 closures and 18 entries without a rating. All 45 positive
scores were in the Bay–Delta. No open zero occurred in this sample.

The 16 forecast tables contained 224 day rows, including 170 with
measurements and 54 without. Of the measured rows, 166 supported a
comparison with holding the last reading and 46 with DSM2 or NOAA's
input. These count quantity and day combinations, not independent
forecast issues. No claims about new prediction accuracy follow.

## Reproduction

Run `python verify_rollout.py` here with both commits available in
the Git history. The script checks the manifests and [browser receipts](chrome.json).
To repeat the site inspection, use the [earlier browser script](../field_release_20261227/public_reports.py)
with Playwright and new output names for Chrome and Edge. Current
responses may differ. Exact reproduction of the service transition
also needs the prior installations and release operator access.
