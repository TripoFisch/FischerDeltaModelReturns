# Can in-transit water extend a short provider file?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-provider-wave-tail-20261227.html) · River budgets and transport · 2026-12-27 · completed

Following the remaining change after the 15 supplied hours helped Wilkins Slough. The approach failed as a rule across all three stations.

## Question

After the available CNRFC hours end, do the changes at the upstream station still on the river improve the existing fallback?

## Method

Use only the same November 24 18 UTC provider, existing joined inputs, USGS and geometry as bay_sacramento_20261227 and bay_arrivals_20261227. Keep the provider and the existing joined input unchanged through hour 15. Then use only the change at the nearest upstream gauge from source time hour 15 minus the reach transit. Cap it at the final known upstream value. For Colusa and Wilkins the upstream station also has a known joined forecast through 15 hours. Use measured upstream history through issue and those joined hours only. For Bend Bridge use the observed Keswick history only and thus no additional signal if the transit is already over. Keep all three station anchors and report any negative or missing values.

## Measured

Score native controls over hours 1–15, then the held joined fallback, holding the measured issue value, and the incoming change on identical available hours 16–24, 25–48, 49–72, 73–120, 121–168, 169–206 and 16–206. Include bias, RMS, MAE and integrated input difference. Require improvement in both RMS and MAE against both fallback controls at each changed site and no adverse RMS over five percent per interval. One incomplete issue cannot justify general use.

## Results

Following the remaining change after the 15 supplied hours helped Wilkins Slough. The approach failed as a rule across all three stations.

Across 191 later hours RMS at Wilkins was 30.54 for holding the measured value, 22.73 for the existing fallback and 18.43 m³/s for the wave. Mean absolute errors were 28.53, 20.26 and 16.24.

Colusa improved from 16.90 to 14.63 overall but lost from 14.06 to 17.39 in hours 169–206. Bend Bridge worsened from 10.24 to 10.33. All first 15 supplied hours were unchanged.

## Physics

Changing the final flow changes a large volume over a long hold. Residuals at successive gauges cannot be added as separate inflows.

## Prediction

One archived issue provides no direct comparison with the provider beyond hour 15.

## Decision

Reject automatic extension of all three forecasts.

## Limitations

Starts six hours apart overlap. Records could have been revised after issue. These are historical measurement-time tests. No production forecast was changed or independently verified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject automatic extension of all three forecasts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-provider-wave-tail-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-provider-wave-tail-20261227.json)
