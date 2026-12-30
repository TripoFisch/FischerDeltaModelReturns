# Can separate low-flow and overflow ratings meet continuously?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-rating-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Joining a measured low-water rating to the parallel flood response reduced stage error in both the earlier and later samples.

## Question

Can a continuous transition at the inferred threshold recover low-flow stage without losing the measured split at high flow?

## Method

Use a monotone measured stage curve ending at the predicted overflow onset, plus two anchored power-law alternatives. Audit folds and previously seen historical visits.

## Measured

Compare mean stage errors by flow regime, recent excluded water years and the older sections. Check continuity and split invariance.

## Results

Across ten earlier sections the joined rating reduced stage error from 0.339 m for a single monotone interpolation to 0.242 m. Extending the flood law downward missed by 2.073 m.

On 69 later sweeps with their water year withheld, average stage error fell from 0.145 to 0.140 m. The seven broad sections improved from 0.124 to 0.074 m. Low-flow error was nearly unchanged at 0.147 m.

Two anchored alternatives gave 0.568 and 0.397 m on the later record. The join remained monotone and continuous and preserved the high branch.

## Physics

The low channel and overflow have distinct controls. Matching their levels at activation avoids the low-flow extrapolation failure.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Retain the continuous rating for a new development site or separate survey. No operational change or forecast credit.

## Limitations

These are local gauge heights at measured flows. Later winters are development data. The ten earlier sections were already examined. Only seven contemporary flood measurements constrain the upper response.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after the area law matched width activation but the extrapolated overflow relationship missed low stages. The earlier total stage results are known.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-rating-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-rating-20261230.json)
