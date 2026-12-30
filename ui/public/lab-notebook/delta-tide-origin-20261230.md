# Does Benicia's tide-dependent sediment supply transfer to an earlier period?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-origin-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The tide-based supply estimate reduced incoming error by 18% at a second origin. It made Mallard Island worse, so the model continues to use the existing 25-hour hold.

## Question

Can the ocean anomaly estimate repeat its benefit on older data when the source history is complete?

## Method

Use five named diagnostic origins in August–November, restricted to complete paired depth histories. Check the boundary separately and score all supported Delta station pairs. A supplemental October period tests boundary support independently of the November targets.

## Measured

Check coverage first. Evaluate the boundary mean on incoming tide and all available quarters. Compare original versus tide-dependent supply at the same interior sites and timestamps.

## Results

The August 19, September 3 and October 3 cases lacked the input series. October 18 had only 518 paired quarters before issue, starting 38.5 hours late. November 2 had 671 paired setup quarters and 1,337 paired targets. The largest difference between the two-sensor interpolation and the prepared history was 0.8 mg/L.

On 675 incoming November 2 quarters, paired-mean RMSE was 8.34 mg/L holding the last observation, 6.56 with the existing 25-hour estimate and 5.37 with the tidal analogue. Relative to the 25-hour estimate, upper-sensor error rose from 5.72 to 6.51 mg/L while lower-sensor error fell from 10.01 to 7.87 mg/L. A paired-depth mean can conceal a loss at a single sensor.

At Mallard Island, standard source concentrations already gave a high bias of 4.72 mg/L. The new input increased the bias to 5.77 and the station RMSE from 5.76 to 6.71 mg/L. The four-site mean RMSE rose from 8.75 to 8.99 mg/L, against 6.79 for holding each station. Both the early and late comparisons worsened. The model was missing a recent Old River observation to hold, so that station did not enter the paired comparison.

## Physics

An estimate that is closer at the incoming boundary can amplify an existing inland bias. The larger Mallard discrepancy remains despite good numerical mass closure.

## Prediction

The input improved twice. The inland gain did not transfer to November 2.

## Decision

Do not integrate the new supply rule or change the active bed. Study separate channel storage, river supply and tide-driven exchange near Mallard before revisiting this input.

## Limitations

The sensor history starts in October. No eligible second origin exists for the summer cases. A supplemental October 21 boundary-only sensitivity was registered but not run, as the prior scope was restricted to the two named windows with prepared forcing.

Hydraulic inputs can reflect later conditions. Only the concentration analogue is restricted to its preceding history. The nominal baseline also uses later retrievals. The inland proxy ranking at Rio Vista is particularly sensitive to one reading, documented separately in delta-ssc-pulse-20261230.

## Reproduction

Rebuild the designated earlier archives using the shared hydraulic and forcing scripts. Run prior.py with each prepared origin folder, the pinned input gauge archive and a scratch folder, as detailed in the replay instructions.

## Record history

- 2026-12-30 · The November 19 trial showed a local benefit. Registered independent date and coverage checks after finding a mid-October start date in the archive metadata, before evaluating earlier observations.
- 2026-12-30 · Restricted the earlier comparisons to prepared November 2 and October 18 development windows. Excluded October 18 for insufficient setup. The initial code rejected seven full days because of an extra lag. Retained complete one-hour changes only and reran the same check with no added data.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-origin-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-origin-20261230.json)
