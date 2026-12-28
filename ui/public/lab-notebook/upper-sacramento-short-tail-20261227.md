# How long does the last forecast value help when a provider file stops early?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/upper-sacramento-short-tail-20261227.html) · River budgets and transport · 2026-12-27 · completed

Beyond the archived 15 hours, keeping the last joined input did better than holding the issue reading at two stations. Both approaches missed large changes later.

## Question

After the first 15 supplied hours in the archived fixture, how close is the river forcing carried on by the regular forecast code?

## Method

Test the existing provider tail from the normal station input code against holding the observation at issue, at hourly USGS timestamps beyond supplied support through December 3 at 08 UTC. Include separate days, the final partial day and the periods 16–24, 25–48, 49–72, 73–120, 121–168 and later. Verify that only values available in the stored file enter the model and that the final held input is the last blended forecast. Do not extend CNRFC scores beyond actual provider hours or assume the fixture is a complete product.

## Measured

Give RMS, MAE, bias and pair count by station and period. Require six retained hours on the first partial day, twelve in each other day and report any missing days. Describe whether the hold is low or high as flow changes. This comparison is a station forcing sensitivity to an incomplete input, not a measurement of full routed or issued forecast accuracy.

## Results

Beyond the archived 15 hours, keeping the last joined input did better than holding the issue reading at two stations. Both approaches missed large changes later.

On 191 later hours per site the fallback versus hold RMS was 10.24 versus 9.95, 16.90 versus 22.88 and 22.73 versus 30.54 m³/s at Bend Bridge, Colusa and Wilkins Slough. Day seven mean errors were −23.03, +20.08 and +31.88 m³/s. Day nine had 14 hours.

## Physics

The rise reached the stations at different times. Constant flow cannot represent its passage.

## Prediction

The later hours test fallback behavior only. They are outside the retained forecast record.

## Decision

Test whether river changes already in transit help. Leave forecast settings unchanged.

## Limitations

The archived issue has only 15 future hours. The provider's full forecast horizon is unknown here. The input comparison uses a historical station record whose issue-time availability could not be confirmed.

The checked-in file may be shortened. It gives no evidence of an actual provider outage.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Test whether river changes already in transit help. Leave forecast settings unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/upper-sacramento-short-tail-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/upper-sacramento-short-tail-20261227.json)
