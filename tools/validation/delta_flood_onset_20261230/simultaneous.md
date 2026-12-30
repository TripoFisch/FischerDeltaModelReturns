# Simultaneous channel records

The public channel response contains 76 observations at Woodland. Seven
measurements have two channel names and the same timestamp. The adapter
writes to a database keyed by source, site and timestamp. No source repair
is part of this experiment. First replay the original rows with the actual
adapter and a new private database. Inject the public reply offline. Repeat
with source order reversed. Report affected visits and differences from
the field station total reading at the same visit and time. Compare the
fit from both recovered sets to show the calibration consequence. This
is a data fidelity test, not a generalization score.

For a diagnostic control, require the same site, exact timestamp, visit
and measurement number. Require two distinct component identities, explicit
main and overflow descriptions, supported units, positive section data
and a matching station flow within two percent of the sum. Sum areas and
flows and use total flow over total area. Report added width only as a
parallel-width proxy. Sections can be measured at different offsets and
must not be connected or assigned a stage solely because of this match.
Reject ambiguous collisions, duplicates, incomplete sections, bad units,
unmatched totals, missing identity and later visits with the same number.
Check that revisits on different times stay separate. Verify exact replay
order invariance and closure. Do not treat rounded component velocity as
a replacement for measured flow. Do not alter the deployed adapter or
store. All datasets are the same Woodland channel development records
and are kept outside the repository.
