# Can a missing future reading hide a valid temperature or sediment value now?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-series-samples-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A gap in the next record hid thousands of valid values in a controlled test. All three reading paths now keep the exact value.

## Question

Can a missing future reading hide a valid temperature or sediment value now?

## Method

Use controlled series with missing values and changes in which fields are available from one day to the next.

## Measured

Compare exact readings, interpolated values and missingness through all three native read paths.

## Results

Each path lost the same 3,879 of 37,702 present values before the change. The earlier reader lost 1,291 temperatures, 1,292 suspended sediment values and 1,296 conductivity values.

After the change all present samples matched. The reader also distinguished all 3,770 missing numbers from 13,824 missing fields. All 55,152 values between records retained the expected behavior.

Four new tests failed before correction and all five passed afterward. The four files from the earlier flood timing tests reproduced exactly.

## Physics

A later dropout cannot change the water measured or modeled earlier.

## Prediction

No improvement in forecast skill is inferred.

## Decision

Retain the exact-time reader fix in the shared native and browser source. Preserve the time grid, gap rules and physical calculations.

## Limitations

The experiment deliberately creates missing values and field changes. Its loss rate cannot be applied to real stations.

These synthetic tests do not measure forecast accuracy or live map rendering.

## Reproduction

Follow the guide to rerun both versions or verify the saved cases.

## Record history

- 2026-12-30 · Registered before testing the read paths.
- 2026-12-30 · Retain the exact-time reader fix in the shared native and browser source. Preserve the time grid, gap rules and physical calculations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-series-samples-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-series-samples-20261230.json)
