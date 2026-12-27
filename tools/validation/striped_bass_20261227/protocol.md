# When and where do fish surveys encounter large striped bass?

Registered December 27, 2026 UTC on 714714e4ad1587cd01b1d2a3422587ff30f2db25.
The [earlier fish comparison](../fish_history/README.md) used the same
survey archive to construct the [monthly factors](../../../regions/sf-bay-delta/fishing.toml).
June led overall, but one gear or place could be driving that pattern.
We cannot call any agreement with the deployed factors independent.
Check the evidence needed to train and test a new seasonal model
chronologically. No model change or angler catch claims.

Use the Interagency Ecological Program survey data in [LTMRdata
v2.2.1](https://github.com/sbashevkin/LTMRdata/tree/3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b),
Bashevkin et al., [EDI data](https://doi.org/10.6073/pasta/0cdf7e5e954be1798ab9bf4f23816e83),
CC BY 4.0. Keep only aggregates in Git. Use the Bay Study and Delta
Juvenile Fish Monitoring Program separately because the previous report
identified these as sources of different seasonal patterns. Read only
the two survey data objects. Do not use CVAS, salvage, or any unlicensed
tables. Keep original receipts, hashes, software and file names.

## Define the measurement

A positive sample has at least one recorded Morone saxatilis with
positive count and measured fork length at least 457 mm. This is the
historical size class. It says nothing about maturity, legal length or
being able to keep a fish. Use surveyed samples only, including zero
catches. Keep unknown lengths and catch quantities separate. Identify
any case where catches cannot be separated from abundance expansions.
Retain uncertainty about absence if fish were not measured. Use survey
and SampleID for uniqueness, inspect repeated lines for conflicts, and
record the local sample date, method, station and location. Classify
using existing [reach definitions](../fish_history/areas.toml).
Keep the Bay, Delta and lower Sacramento river separate. Exclude
unsupported locations. No inferences from one gear type to another.

Use 1980–2005 for development, 2006–15 and 2016–25 for two later
comparisons. No 2026 survey outcomes. Count valid samples and samples
with a qualifying fish for each survey, method, reach and period.
Keep any empty cells. Require 200 samples and 20 positives per reach
and survey in each period before considering a new calendar test.
Report measurement limitations and coverage failures. Verify time,
place and size definitions against the original implementation.
This is support only. Register a separate forecast test before computing
errors or selecting any model.
