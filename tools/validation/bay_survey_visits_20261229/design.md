# Field measurement interpretation before the visit query

The [USGS migration guide](https://api.waterdata.usgs.gov/docs/ogcapi/migration/) distinguishes channel components and physical field measurements. A field visit can include multiple measurements. The previously archived reports cover 2,066 channels, 2,036 measurement groups, and 1,623 visits. They include 21 simultaneous component groups at six stations. One has opposite signs. The separate field report may have been calculated from these very readings. Agreement corroborates an accounting convention. It does not independently validate a meter.

## Linking rules

Query only stations with eligible earlier records. Filter discharge 00060 and gauge height 00065, require compatible units, retain status and missing values. Omit incomplete pages from primary comparisons. The primary join uses station, visit and exact UTC timestamp. Ties and absent identifiers are ineligible. Preserve the earlier measurement number and validate it if reported in both services. Secondary analyses may use mutual nearest timestamps within 15 and 60 minutes of the same visit. Only one-to-one unique nearest matches count. Never match by a value. Summaries retain negative and near-zero discharge and distinguish duplicate rows from several distinct field components.

## Accounting and numerical precision

Compute a signed sum once per group. Keep the limits from raw decimal strings, using half the last unit independently per reading. A separate sensitivity permits coarser significant-figure resolution or fixed percentage. In relative error use at least 1 ft³/s in the denominator near slack and display residuals in absolute units too. The alternative aggregates in the plans are diagnostics. Distinct channel locations need not occupy a common cross section.

## Conditional hydraulic comparisons

Restrict the diagnostic geometry tests to earlier visits through 2022 and evaluate separate 2023 and 2024 sets with later measured discharge supplied. For stage tests also supply the observed matched gauge height. Omit shared visits across splits. The main area error is the square root of the equal-station mean squared log ratio. Preserve support counts, physically impossible estimates, and adverse changes. Require positive observations and finite fits, no 2025 or later observations, no future matched values in training. Preserve negative-flow geometry as its own diagnostic. A summary discharge does not justify merging areas or inferring hydraulic connectivity. No operational change or new production measurements.

The source queries are bounded by the exact earlier station list, 32 total calls including retries, and a 3.5 MB response cap per request. The allotted time is shared with a separate prospective Thermalito station check. Stop on a rate-limit reply.
