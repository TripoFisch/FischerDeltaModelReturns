# Do the Pompton replay checks depend on which tests run first?

Registered December 27 UTC at `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`
after the staged [notebook delivery](../observations_release_20261227/protocol.md)
reported five setup errors for `test_pompton_flow.py`. The broader
local suite passed earlier. The error was a missing `river_trial`
import when the Pompton tests ran before the flow tests. Investigate
test isolation. No model code, benchmark change, new observations
or change to the planned public evidence revision in this experiment.

## Frozen checks

Run the original Pompton and Pompton flow tests separately, together
in both orders, and with the Green and Passaic tests first. Try the
three published flow commands as independent processes. Compare
the same archived error and coverage summaries including all rejected
runs. Check imports with a clean Python path using only the project
and installed test dependencies. If the cause is an implicit path
left by a cached module, explicitly supply the dependent study paths
in the test fixture. Keep the historical trial scripts untouched.
Record failures and limitations. Preserve any evidence file linked
to a prior lab entry byte for byte.

Require all orders to pass with no change to the archived flows,
reported scores or decisions. The staged source should pass every
original check independently in fresh processes before the evidence
can be published. If a standalone replay fails, stop publication and
repair reproducibility first. Do not skip or relax tests.
