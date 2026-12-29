# Keep the existing launch routing

Registered after the September 3 identity run stopped before producing
a score. The first instrumentation checked for no junction splitting
anywhere. The ordinary chemical initializer can enable a separate
river routing if both required launch records exist. The September
run reached this assertion just after initialization, during the
first forecast call at line 71 of tp_resolution.run. Disabling the
standard control would break the experiment.

    tp_feedback.py sep03 mzero
    hook line 74
    assert block.split is None and block.tidal_return is None and not block.variance
    AssertionError

The corrected driver is tp_disjoint.py. Use it for the September 3,
October 18 and November 19 transfers, with the same controls and arm
names, and record all water and transport identities again. Require
any existing split to be the normal JunctionSplit, use a different
node and no terminal port or cell and stay at a fixed location.
Audit every substep. The routing call stays in its original order.
Keep all other guards, experiment limits and prior numerical
thresholds. No intervention in the initializer. No equation,
source, sensor or physical change to the previous driver.
The first partial test wrote no trace, station data or forecast.
If a shared location is found, reject this arm rather than
disabling the existing rule.
