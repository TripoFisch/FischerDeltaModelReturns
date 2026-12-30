# Did the Woodland gauge measure actual wetted cross sections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-section-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Actual USGS sections show a dramatic shift from a narrow low-flow channel to a broad floodway. A single two-kilometre rectangle cannot represent both.

## Question

Can direct field measurements explain the physical width and storage hidden by the level floodway surface?

## Method

Query official USGS measurement catalogs for public field observations and measured widths, stages, velocities and areas. Retain uncertainty, quality and missingness.

## Measured

Check timing with satellite acquisitions, independent flow and stage support, area closure and the scale of the rectangular assumption. Do not interpolate missing field observations.

## Results

Ten channel measurements paired exactly with ten field visits across 1998, 2006 and 2011. Each had a station discharge and local level. No usable measured flood image occurred on a visit day.

Widths were 53–64 m on the five visits at 29–331 m³/s. The five larger measurements at 507–6,031 m³/s spanned 975–2,545 m. At 1,937 m³/s in March 2011 the reported section was 2,051 m wide and 4,989 m² with mean speed only 0.387 m/s.

At one 2006 visit the channel record gave 213,000 ft³/s against 239,000 ft³/s for the station. At a 1998 visit area times velocity was 3.4% lower than the reported channel flow. Both visits were kept, with an additional sensitivity that omits them.

A hypothetical uniform two-kilometre reach missed width by 1,214 m, area by 1,184 m² and speed by 0.514 m/s on average.

## Physics

A narrow occupied channel and lateral floodway are supported by field measurements. The visits alone do not establish a bank elevation or a single invariant cross section.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Use the measured geometry as a direct constraint on future development. Keep reported channel and station flow separate, including their disagreements.

## Limitations

The gauge-level records have no explicit vertical reference. Bridge, boat and unspecified positions may sample different cross sections. Only the 2011 records consistently describe a 300-foot downstream offset.

A field visit is not a simultaneous survey of all standing water. A daily mean may depend on the station rating and cannot substitute for an independent snapshot.

## Reproduction

Follow README.md in tools/validation/delta_flood_boundary_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered before retrieving field measurements for these dates. Previously used daily discharge alone cannot describe a cross section.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,080 position, 216 flow and 36 bank checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-section-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-section-20261230.json)
