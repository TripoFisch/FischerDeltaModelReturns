# Is the lower-gauge direction robust to publication delay and meter uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-uncertainty-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Van Sickle improved in both windows under every timing and meter-scale scenario. The second summer gain was much smaller than the winter gain.

## Question

The downstream lower reading benefited in two cases. Does that survive holding back the latest measurements or weakening confidence in the direction?

## Method

Freeze the two previously tested Van Sickle arrivals and unmodified comparison profiles. Refit the local trend and phase at every nominal issue after truncating all earlier measurements by 1, 6 and 24 hours. Compare the gated tidal response, reversed direction, internal delay and first-passage estimate against their own delayed controls. Preserve the previous coverage rule on the retained training interval and the original eligibility for targets.

For a separate uncertainty diagnostic retain the original cutoff. Alter the imported and local lower conductivity independently by equal and opposite 3% and 5% calibration changes for the whole record. Use the corresponding changed local target at verification and the unchanged launch clock. Separately perturb just the position of the remote prelaunch record by one quarter hour each way, leaving endpoints missing. Never move a future reading before issue.

Check the contribution from travel by replacing directional passage with a uniform half weight and a dummy source equal to the local estimate. Evaluate reversal by forcing the opposite estimated current sign in the last arrival fraction. Keep all variants including losses. Check whether the imported signal is enough without a physically correct timing rule.

## Measured

Require an incremental gain on both supported receiving windows and record all inactive cases. A claim about directed passage also requires superiority to the uniform weight, inverted sign and zero-lag estimates under the nominal comparison. No new stations become eligible.

## Results

Twenty station and scenario combinations came from two windows. The inward tidal delay beat the corresponding local trend in all twenty. These are perturbations of the same evidence, not twenty independent tests.

With a day missing, January error fell from 2,980 to 2,040 µS/cm and August from 1,080 to 1,037. The original January tidal forecast gave 1,634 versus 2,002 without lag and 2,531 with reversed phase exposure. August gave 1,256 versus 1,262 and 1,281 respectively.

Moving the other meter by one quarter hour gave August errors between 1,253 and 1,262. The six-unit nominal benefit over the simultaneous mixture is too small to distinguish the exact mechanism reliably.

## Physics

The imported slow signal carries information. The evidence for its correct arrival phase is stronger in January than in August.

## Prediction

Stable improvements here do not establish a general causal salinity forecast.

## Decision

Keep this version as a candidate for a different campaign. No inlet or solver change.

## Limitations

Only two previously inspected Van Sickle windows are usable. These perturbations are sensitivity scenarios, not official gauge accuracy statements or issue-time certificates.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep this version as a candidate for a different campaign. No inlet or solver change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-uncertainty-20261229.json)
