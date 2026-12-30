# How much apparent stage difference survives the clock check?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-contrast-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The unusually large Turner to Rough and Ready Island level difference mostly disappeared under the suspected stage timing. The current discrepancy remained.

## Question

Does the unusually large level contrast during the rise persist if only Turner stage labels were an hour early before November?

## Method

Compare the same valid quarters twice. In the diagnostic case only, pair Turner stage labeled one hour earlier with the nominal time before November. Leave all other levels and every flow unchanged. Repeat both November controls without any displacement.

Remove the full matched period mean before computing stage contrasts. Compare their hourly changes, RMS differences and correlation with the Turner flow discrepancy.

## Measured

During the October rise there were 276 paired flow and stage quarters at Turner and Rough and Ready Island. Repeat across five neighboring stations and the seven existing starts.

## Results

On the October rise, RMS stage-contrast error fell from 18.02 to 2.68 cm. The measured standard deviation changed from 19.19 to 3.47 cm while the modeled value stayed at 2.08 cm. Correlation of contrast and flow errors fell from 0.832 to 0.502.

All 25 earlier comparisons across five neighbors and five starts had smaller centered contrast errors. November controls remained identical. On the 276 shared rising quarters, 144 current directions were still wrong under either stage treatment.

## Physics

A level contrast contaminated by a clock discrepancy cannot establish a hydraulic pressure gradient across a branch.

## Prediction

No change to discharge or downstream transport was made or tested in this stage sensitivity.

## Decision

Do not use the raw stage contrast to size hydraulic corrections. Verify the Turner level timestamp separately and continue testing the independent direction error.

## Limitations

The conditional clock is a diagnostic scenario. Vertical datums and absolute station clocks are unverified. Neither measured level is a pressure measurement at the actual junction.

## Reproduction

Run review_gauge.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Confirmed that stage timing materially changes the apparent gradient. This did not repair any current sign.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-contrast-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-contrast-20261230.json)
