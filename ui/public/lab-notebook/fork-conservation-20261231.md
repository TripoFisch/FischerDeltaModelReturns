# Can moving water between Sutter and Steamboat resolve both current errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-conservation-20261231.html) · Forecast scoring · 2026-12-31 · completed

Even with perfect knowledge of both errors, redistribution alone could remove at most 24% of the linked case’s later squared flow error. It could address a larger part of the twice-daily tide. The November miss was mainly in the combined flow.

## Question

How much of the measured two-branch error can be removed in principle without changing the total flow or reversing either modeled branch?

## Method

Verify the topology and orientation between the two forks. Reconstruct all previous station positions from the same endpoint records for Sturgeon, matched DSM2 and two development cases. Keep timestamps with both measured flows and both measured stages. Score the earlier and later groups separately.

Split squared error into a common component and a component that equal and opposite changes can address. Report the theoretical lower bound and a stricter bound that cannot reverse flow at the entrance or on the way to the instrument. Repeat for centered errors, each week and the two semidiurnal fits.

Check the size of modeled storage changes along the connector and up to both station sections. Estimate the acceleration head scale for the ideal semidiurnal exchange. No correction is applied to a forecast.

## Measured

Paired RMS flow error per branch, signed common and differential error energy, best possible direction-preserving and unrestricted fixed-sum bounds, semidiurnal head and exchange scales.

## Results

Four of the six starts had adequate paired coverage. The two supported later dates provided 2,663 common timestamps. On these paired samples at the current operator coordinates, original Sturgeon scored 43.88 m³/s per branch, matched DSM2 43.89, the paired split 38.84 and the linked development case 39.05.

For the later linked case, an unrestricted redistribution could at best lower error from 39.05 to 34.04 m³/s. Preserving flow directions raised that bound to 34.23. The opposing component accounted for 24.0% of squared error, 30.5% after centering each branch and 58.1% of the twice-daily harmonic error. The expanded tide fit gave 59.0%.

The opposing share was 54.3% in the October 3 launch and 18.3% on November 19. The RMS error in the sum of branch rates grew from 29.63 to 91.88 m³/s while the modeled RMS storage tendency stayed near 16.75 and 16.55. None of the four models passed the split-only decision rule.

The semidiurnal exchange amplitude associated with the mathematical bound was 16.24 m³/s in October and 20.99 in November. The corresponding inertial head scale along the main connector was under 1 mm on both dates. The upstream modeled contrast amplitude was about 16 mm, before considering any full momentum adjustment.

## Physics

The two branch entrances lie on different nodes separated by a 2.54 km reach. Both nodes have prescribed forcing entries, and the branch meters sit downstream. An opposite rate change can reduce one component of the current error without changing the summed error. The pressure scale alone cannot decide whether such a change is physically available.

## Prediction

The hindsight limits are not model scores. They show why current timing can benefit from a better branch representation while most of the pooled error remains in shared throughput. October and November do not support the same priority equally.

## Decision

Keep the split test as a bound. Trace the shared November error through upstream and downstream flows, external terms and storage before changing branch geometry or operating rules.

## Limitations

The later evidence rests on October 3 and November 19. October 18 had 847 paired samples and November 2 had 343, below the original minimum. Clock and operation uncertainty remain.

Prescribed external inputs can be zero. A forcing entry alone does not prove diversion. The acceleration scale excludes friction and backwater. Absolute measured level differences were not used because the current station reference is unresolved.

## Reproduction

Run split_bound.py and verify_bound.py as described in reproduction.md. Use only the sealed model endpoint records and the six original measurement supports.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the split test as a bound. Trace the shared November error through upstream and downstream flows, external terms and storage before changing branch geometry or operating rules.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-conservation-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-conservation-20261231.json)
