# Did any laboratory sediment samples overlap the first Delta sediment replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-grabs-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

No published laboratory sediment result overlapped either November replay in the sources checked. Continuous optical readings are available, so we measured how well those optical conversions agree with older physical samples in separate experiments.

## Question

Can we test the reconstructed suspended material directly against a laboratory sample, at matching place and time?

## Method

Search the whole Delta from 37.65 to 38.65° N and 122.3 to 121.15° W. The two issue dates were November 2 and November 19, 2026. Request full days through November 16 and December 3 so partial days at the edges are included.

Query USGS discrete results by code 80154 and by analyte. Cross-check the Water Quality Portal over the whole interval. Check the latest matching analytes in California's main and augmented chemistry files. Use earlier periods as positive controls for empty responses.

## Measured

Count actual suspended sediment concentration results in mg/L. Require eligible laboratory method, sample time and location away from model inputs for a direct check. Exclude estimated continuous concentrations, water cloudiness and total suspended solids.

## Results

All four USGS queries and the combined portal query returned valid headings with zero records. The same USGS code returned 1,258 earlier records at 34 stations since January 2025. The latest was sampled on September 29, 2026. The portal control from February 1 through March 15, 2025 returned 195 rows.

Among suspended and sediment analytes, the main 2026 California chemistry file returned total suspended solids. The latest suspended sediment concentration sample in the augmented file was dated November 15, 2025.

Zero matches means no measured concentration error, no matching last-reading result and no head-to-head forecast comparison can be reported for these replays.

## Physics

No physical comparison with the model was possible in the target windows.

## Prediction

There are no eligible pairs on which to score a sediment prediction.

## Decision

Keep November sediment results labeled as optical estimates, and revisit the same dates when more direct samples become public. No change to the solver or live gauges.

## Limitations

This is an availability check on December 30, 2026. Samples can take months to reach a public archive. The portals share data. These results cannot establish whether a crew collected a sample or when a future release will include it.

The November simulations reconstructed a past period. They were not issued forecasts.

## Reproduction

Use the archived public responses listed in sources.json. Run field.py as described in README.md and check the search section of screening.json. The original query URLs and response hashes are retained. The screening stops if the source vintage changes.

## Record history

- 2026-12-30 · Registered a laboratory sample audit in private scratch while checkpointing the previous studies, before opening any new observations.
- 2026-12-30 · Verified empty contemporary coverage with nonempty controls and opened separate historical measurement tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-grabs-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-field-mud-grabs-20261230.json)
