# Does recovering a missing river reading change which spikes pass?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-recovery-screen-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Removing previously observed times before checking a retry admitted isolated temperature spikes and erased part of a sustained rise. The corrected reader agreed with regular screening across 6,360 synthetic trials and kept earlier receipts intact.

## Question

Can we screen recovered samples consistently with a regular download without changing the original receipts?

## Method

Compare normal CDEC pages, an empty success followed by a complete retry and a retry containing only gaps. Exercise individual and batched reads using synthetic gauge records.

Check cached values, flags and first and last receipt times, including disputed replacements. Test regular revisions, station and sensor isolation, and recovery at the boundaries.

After the first fixture replay, use every admissible six-reading pattern of 15 and 30 degrees Celsius, across three reporting intervals and both adapter interfaces. Compare each missing reading with the regular complete download.

## Measured

Reject isolated temperature excursions above the existing three degree rule when the adjacent values support rejection. Preserve multi-sample excursions, even when the peak spans cached and missing values.

Keep ordinary fetch revisions and existing query budgets intact. Apply no new physical thresholds. Require focused regression tests to pass.

## Results

In a 15, 30, 15, 15 degree series the original retry accepted the isolated 30. In a separate two-hour peak it discarded one of the elevated readings. Both problems occurred in single and batch calls.

Across 6,360 synthetic trials the original retry accepted 1,368 readings the complete download rejected, and discarded 144 it supported. Both corrections matched the 12,312 expected fills. All versions preserved 23,784 previous receipts.

A separate test caught the intermediate reader replacing a 17 degree regular observation with a 16 degree retry for the same time on an overlapping date. Keeping the ordinary observation in both orders fixed the remaining two failures.

On the same 65 focused checks the original version passed 51, the first correction 63 and the final version all 65. Ordinary revisions received a new timestamp and recovered values remained absent at the earlier cutoff.

## Physics

The reader keeps the existing sensor limits and spike rule. Only plausible stored samples exactly one reporting tick away can supply missing context. This changes no water physics.

## Prediction

The control was the regular download of synthetic observations. No live gauge or forecast accuracy claim follows.

## Decision

Retain both corrections in the local California reader. Preserve the ordinary retry budget and do not rewrite historical data or issue a new forecast.

## Limitations

Constructed cases test observation handling. They cannot establish sensor accuracy or field forecast skill.

The store infers reporting intervals from times. Gaps without adjacent support, true instrument accuracy and independent concurrent writers are unresolved. The scenarios repeat the same synthetic values and do not measure a real-world error rate.

## Reproduction

Run the offline commands in the study guide from this revision. Reconstruct both controls in separate temporary directories. The focused checks on those controls must bypass the test path override, as verified by their distinct failure counts.

## Record history

- 2026-12-30 · Registered simulated gaps, ordinary revisions and receipt protections before observing the new fixture outcomes.
- 2026-12-30 · The unmodified reader failed 11 of the 56 initial checks. The first correction passed 56. Registered a complete six-reading synthetic sweep and additional clock and overlap controls before the broader checks.
- 2026-12-30 · The first candidate passed all 61 checks and matched every six-tick control. Registered a remaining overlap check for an ordinary observation and a retry delivered at the same previously unoccupied time before testing both response orders.
- 2026-12-30 · Observed a remaining failure when a regular page arrived first. Preserved ordinary-page priority across overlapping dates and repeated the sweep. Discarded a comparison that loaded the latest code on every run, isolated the earlier readers and confirmed the differing failures before retaining both changes locally.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-recovery-screen-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cdec-recovery-screen-20261230.json)
