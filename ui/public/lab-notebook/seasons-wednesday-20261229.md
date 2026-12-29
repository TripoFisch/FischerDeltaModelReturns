# Where are the missing March weather forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-wednesday-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

The longer Wednesday file recovered both missing March weather forecasts. The November gain did not transfer cleanly.

## Question

Can the longer Wednesday GEFS retrospective product recover March at the originally registered two-week horizon?

## Method

The 15 March 2017 Days 10–16 object returned HTTP 404. The original routine stopped before 29 March. Both dates fell on Wednesdays. NOAA's [GEFSv12 project plan](https://ufs.epic-dev.noaa.gov/wp-content/uploads/2025/05/Copy-of-Copy-of-GEFSv12-Project-Plan-Draft-v0.0.pdf#page=33) describes a longer 35-day Wednesday reforecast. Preserve the failed receipt and original coverage.

On the same public NOAA server request at most three files, only the Days 10–35 air temperature for 15 March and the Days 1–10 and 10–35 temperature for 29 March, 00 UTC control. No retries on the original file. Keep the cumulative 350,000,000 byte ceiling across both studies. Wait three seconds between requests and stop on any failed response. No additional weather dates. Read the already archived 15 March Days 1–10 file unchanged.

Use the original clock and temperature controls, station locations, bilinear and nearest rules, and support limits. Trim every measurement used by a predictor to leads 1–336 h. Keep long-product file metadata beyond day 14 separate from included values. Do not use any additional water observations. Reapply the fully frozen weather formulas, quality and clock checks. Require the new and old nonweather traces and all November scores to agree exactly before treating the ledger as evidence.

## Measured

Report support, quantity, issue identity and cadence separately. Require all preceding weather tests including the paired-forecast decision rule without any parameter changes. Keep gains sensitive to common six-hour cadence and heat exposure separate. Do not use this post-result repair as a blind transfer.

## Results

All three added files returned complete records. Total weather retrieval was 254,256,813 bytes. Every issue supplied 96 lead times up to 336 hours after cutoff. No later forecast temperature entered the comparison.

The supplemental run exactly reproduced 520 March nonweather traces and all November scores. Against the 48-hour filter, the two-reservoir method improved pooled error from 2.475 to 2.223°C. Its March error rose from 1.697 to 1.758°C. Week-two March error rose by 0.636°C.

Fast-only response reached 2.160°C overall but worsened one issue by 0.785°C. Across all launches it reduced absolute cold degree-hour errors from 2,072 to 1,997. It increased error in the warmest tenth of readings from 1.932 to 2.090°C.

## Physics

The issue dates are historical. This is a reforecast generated later, without measured future weather.

## Prediction

The post-result coverage repair recovered every forecast horizon. It also exposed a seasonal loss and a large individual error.

## Decision

Do not promote the two-reservoir or fast-only formulas. Test the absolute heating and cooling of the column, then transfer to independent instruments.

## Limitations

Both water targets and both earlier November weather comparisons have been inspected. The original absence remains in the primary study. These are model reforecasts generated after issue time.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not promote the two-reservoir or fast-only formulas. Test the absolute heating and cooling of the column, then transfer to independent instruments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-wednesday-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-wednesday-20261229.json)
