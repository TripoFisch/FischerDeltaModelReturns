# Reproducing the Pompton checks in a clean interpreter

During [the notebook release](../observations_release_20261227/README.md),
five tests stopped at setup before any forecast comparison. The passing
full suite had already imported a helper from the Green and Passaic
study. The shorter suite lacked that import. We [registered a separate
test](protocol.md) on December 27 UTC at `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`.

## What changed?

[The earlier code](../pompton_20261227/tributaries.py) adds a directory
to Python's search path when the module first loads. The earlier
Pompton tests restore the path but leave the module loaded. The
following flow tests could no longer find `river_trial`. The
[fixture](../../../python/tests/conftest.py) now supplies that path
for the Pompton flow module and removes it afterward. This preserves
the original test, all three research scripts and the archived scores.

| Tests in execution order | Original | With the fixture |
| --- | --- | --- |
| Pompton | 2 passed | 2 passed |
| Flow | 5 passed | 5 passed |
| Pompton then flow | 2 passed and 5 setup errors | 7 passed |
| Flow then Pompton | 7 passed | 7 passed |
| Green and Passaic, Pompton, flow | 11 passed | 11 passed |

The three original [replay commands](../pompton_flow_20261227/README.md)
also passed in fresh interpreters on the runner. All six archived
JSON files were unchanged after the local replays. This repair affects
only the test environment. The original model decisions stand.

## Reproduction

With the project's test dependencies installed, run
`python check_orders.py` here. It starts a new process for each order,
runs all three standalone commands and checks the data hashes.
To reproduce the setup error, use the same script in a checkout
of the original commit with the original test configuration.
The old order exits with a failure by design.
