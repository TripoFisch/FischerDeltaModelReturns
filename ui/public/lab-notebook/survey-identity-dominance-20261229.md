# Does Freeport dominate because one visit contains many observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-dominance-20261229.html) · Field survey identity · 2026-12-29 · completed

Freeport contributes dozens of readings from only seven visits per year. Equal station weight limits its effect.

## Question

Freeport supplied 325 archive rows in 51 visits. Can repeated observation times influence the broad skill assessment or its underlying fit disproportionately?

## Method

Use unchanged 2017–22 production fits at held measured discharge for 2023 and 2024. Compare weighting each row, each visit within a station, each measurement within a station and each station. Contrast all raw valid observations, the original keyed store and a visit with only one complete field record. Report support for Freeport, Wheatland and Yolo Bypass explicitly. Confirm exact reproduction of the keyed baseline. Keep reverse and ambiguous rows separately counted.

## Measured

No gate may be based on a different target sample than its competitor. Treat all changes here as accounting sensitivities, not forecast skill.

## Results

The 2023 and 2024 legacy samples contain 227 and 287 records including 42 and 52 from Freeport. Equal station area log errors reproduce at 0.29974 and 0.36237. Weighting all rows equally changes these to 0.28045 and 0.36813.

Equal visit weight within a station gives 0.29316 and 0.37065. Omitting Freeport entirely gives station-balanced values of 0.30543 and 0.36837.

## Physics

Repeated observations matter in a reversing channel and can greatly exceed the independent visit count.

## Prediction

The differences measure accounting choices for the same estimates. The station-balanced comparison remains useful alongside visit counts.

## Decision

Retain the station weighting and report independent visits with sensitivity to repeated profiles.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-dominance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-dominance-20261229.json)
