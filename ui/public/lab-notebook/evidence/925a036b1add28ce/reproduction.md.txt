# Coverage from metadata alone

The November 19 development window starts at noon UTC and ends at +332 hours. The December 31 comparison uses midnight UTC and the requested +336 hours. This is a test of evidence in two frozen folders. It is not a test of live forecast accuracy. The earlier dates cannot borrow guidance from the later snapshot. A forecast valid from midnight may be calculated later. We apply midnight as a strict availability cutoff in this diagnostic, without assuming a real publication deadline.

## Records

* The archived region configuration identifies five airport forecast grids from Redding to Sacramento. Their temperature, humidity, wind and precipitation products are distinct from deterministic flow at Freeport. Weather guidance available at an airport is not itself routed Sacramento water. The regional Delta boundary requests the FPOC1 river forecast.
* The [forecast center's hourly files](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php) have a shared time column and a row of field types. In the latest eligible Lower and Upper Sacramento ZIP by label, verify the inner file label, identify selected QINE field names, then take just the row-clock prefixes. This measures the reach of a product clock. It cannot certify a populated column, an intact point value, an unbroken delivery, or an original acquisition time.
* The SQLite queries read identity, issue, target and receipt fields. An authorizer rejects value reads. For each point and parameter, raw counts stored target times. Issued also requires a label no later than the cutoff. Received additionally requires a timely database write. One issue restricts the remaining times to the latest timely tag. This avoids silently assembling a long forecast from different versions. No column value is opened or tested for validity. A blank or revised value might make actual usable coverage shorter.
* Week two excludes exactly +168 hours and includes +336 if the archive reaches it. All labels use UTC. Untimed products are ineligible. Later ingestion can overwrite a timely version. Missing evidence of a timely hour is not proof that no weather or river forecast was originally distributed.
* The code can separately use a complete GEFS precipitation ensemble for unmeasured runoff. A missing GEFS directory or SQL series in these two specific snapshots does not establish what was present on a different machine, in another archive or at a later publication. The hourly weather grids do not prove receipt of a 31-member precipitation ensemble.

## Reproduction

Use the same private study environment as [Freeport provenance](../freeport_origin_20261231/plan.md). Run `sac_coverage.py ARCHIVE_BASE SCORING_SNAPSHOT NEW_REPORT_JSON` with only the frozen November model archive and December scoring snapshot. Use `sac_coverage.py` without arguments to check the aggregate coverage.json. Avoid all later issue folders, raw observations, prospective locks and forecast payloads.
