# Can one tide station calibrate sediment measurements across depths and sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-depth-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

At Benicia Bridge, the deeper bottle contained more sediment on 44 of 47 paired days. At Mallard Island it did on 28 of 41. A conversion based only on Benicia improved Old River estimates but made two other sites worse.

## Question

Do optical conversions developed at Benicia Bridge carry over to independent sites with physical samples, and do sample depths matter?

## Method

Use USGS point samples analyzed for suspended sediment. Screen 949 results from eight sites. Retain 416 accepted samples from 2015 to 2025 after checking laboratory methods, reported depth and quality. Pair upper and lower bottles taken within 30 minutes.

Match each bottle to approved USGS optical data in the same class at the same recorded time. Train only on the 32 complete two-depth Benicia days. Compare a single log-log conversion and one with a separate depth effect against regional coefficients at independent sites.

## Measured

Report deeper minus shallower laboratory concentrations in mg/L, days with a positive difference and the time between bottles. Score estimates on identical days and samples. Use mean absolute error and root mean squared error. A lower value is better.

## Results

At Benicia the median paired difference was +18 mg/L and the median ratio was 1.67. At Mallard the median paired difference was +3 mg/L and the ratio was 1.09. A typical pair was taken 15 minutes apart.

At Old River near Byron, root mean squared error fell from 8.37 to 4.77 mg/L with the common Benicia curve and to 5.01 with the depth term, over 28 samples. At Mallard it rose from 48.94 to 49.77 and 50.11 over 81 samples. At Rio Vista it rose from 2.26 to 12.20 and 6.41 over only eight samples.

The depth-aware curve cut Old River mean absolute error from 4.31 to 2.27 mg/L. Its day-resampled interval for the change ran from -4.88 to +0.25 mg/L. Mallard mean absolute error increased from 12.57 to 16.09. No suitable USGS optical series under code 63680 appeared at four other sites. Separate California data cover Holland and Turner cuts.

## Physics

The vertical difference is substantial at Benicia. The smaller, less consistent Mallard differences caution against imposing an identical vertical profile throughout the estuary.

## Prediction

Transferring the Benicia conversion helps one independent optical series and hurts two. These are historical measurement errors, separate from Sturgeon forecast skill.

## Decision

Do not replace the regional conversion or infer a new sediment boundary from the Benicia depth ratio. Preserve depth-specific data to test vertical transport independently.

## Limitations

The sample classes approximate depth. These are point samples separated in time. They do not measure the depth-integrated sediment flux. One Mallard sample has very large influence and remains in the primary result.

Use of regional coefficients with USGS FNU readings here is diagnostic. California's normal Mallard and Rio Vista instruments report NTU. The two scales were never pooled. There was no independent instrument uncertainty interval on the retained records.

## Reproduction

Run score.py with a new JSON output path. Compare paired_lab and usgs against score.json. The sample IDs and units are in samples.csv. Screening counts include rejected records and insufficient coverage.

## Record history

- 2026-12-30 · Registered a cross-site test before inspecting historical measured values. Contemporary USGS sample searches had returned empty.
- 2026-12-30 · Completed the predeclared boundary-only fit and independent site check. Rejected an across-site replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-depth-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-field-mud-depth-20261230.json)
