# Can a model version carry only its own intake water through the canals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-canal-version-20261231.html) · Canal transport · 2026-12-31 · completed

A guarded publication candidate derives canal water from the Delta of the same version. It reproduces all 92,377 supported forward concentrations within encoding precision and masks 23 unsupported samples. No original source or saved prediction was changed.

## Question

Can a changed upstream network supply all four export canals without inheriting another model’s chemistry, clock or donor files? Which concentration is physically available at a storage intake?

## Method

Identify changed networks and their declared canal dependencies from the region and actual issue handoffs. Build the canal within the same version before deriving diagnostics or collecting any ledger samples. Fail the affected version on missing or ambiguous intakes, unaligned clocks, stale sources or corrupt fields. Never take a spare canal from the default version in those cases.

Read the same published upstream fields on the native clock. Preserve prescribed flow, area, physical midpoint travel and the established adjacent-channel intake estimate for this source-only candidate. Where delivery from the first known upstream record does not reach the sample, mark chemistry as unsupported. Keep the same exported volume, paired outlets and source clocks. Do not insert a missing quality indicator from another model.

Audit the explicit pool concentration separately from the adjacent-channel proxy for matching times and report differences. The archived pool data can reveal sensitivity, but they cannot identify the actual pump mixture without independent intake observations. A changed pool rule needs a distinct numerical or observational decision.

Check both archived branches with the public field reader. Verify source geometries, handoff identities, variant clocks and data in both directions through the publishing and native-field pipeline. Compare the guarded outputs with the direct replay. Confirm that bad inputs cannot silently substitute another issue, that the reference remains byte-identical, and that existing ledger records cannot be revised. Record source hashes and timing without embedding administrative paths.

Test a shifted initial clock, incompatible geometry, conflicting labels, stale reach and deliberately mismatched flow and quality inputs. Never publish a variant if the required upstream source fails. Declared changes apply only to future issues after a separate release review.

## Measured

Availability, same-source agreement, count and location of masked samples, material differences at the storage intake, source metadata, timing and boundary integrity.

## Results

Registered after an independent reconstruction found 23 forward cell-hours whose upstream delivery predates Sturgeon’s shorter history. No guarded candidate or storage concentration comparison was run before this entry.

The independent full rehearsal preserved every reference field and all unrelated Sturgeon files byte for byte. All 92,377 supported future canal samples matched the direct Sturgeon replay exactly for conductivity, salinity and temperature. The largest sediment difference was 0.000258 mg/L within the encoding bound.

The source receipt counts 24 missing initial midpoints after the Delta’s 00:15 UTC issue. Of those, 23 occur after the regional 01:15 UTC clock. The missing stratification indicator was omitted. Pumping, channel area and valid chemistry remained present.

The private receipt test recorded 5,841 Delta predictions and no canal forecasts at gauges. Incorrect activation tokens matched no issue, correct simulated activation matched both branches and a subsequent retry changed no previously certified issue. Seventy-two targeted tests passed.

The Clifton Court storage concentration differs from the three connected channels by 41.00 µS/cm RMS, 0.406 °C and 4.71 mg/L over 1,344 samples. A distinct historical pumping-plant comparison is warranted.

## Physics

Canal flow follows export at its own upstream node or pool. At a junction the existing implementation approximates intake water by the connected channels. A storage pump may instead draw a distinct stored concentration. For a sample whose midpoint volume exceeds cumulative delivery since the first intake record, the earlier water is unknown.

## Prediction

The private version should reproduce each supported value of a direct, single-source canal calculation up to encoding roundoff. Preserve the reference fields. Leave unsupported chemistry unreported, include pumping at all supported times, omit unprovided variables and retain a receipt linking each intake to the exact supplying network. Keep a changed pool mixing rule separate.

## Decision

Retain the guarded source correction for release review. Use the selected network’s own exports before collecting new variant predictions. Keep the connected-channel assumption unchanged in this candidate. Require independent measurements to justify a different storage donor.

## Limitations

Isolated replays provide no future observations. Pump volumes, hydraulic travel approximations and donor mixing are distinct sources of error.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Replay this archived issue using the study commands and a new private output. Keep the reference, alternate, and any scratch activation records separate.

## Record history

- 2026-12-31 · Registered source integrity and a separate pool sensitivity check before implementing either test.
- 2026-12-31 · Completed the isolated checks on the archived issue. No publication, prior score revision or forecast accuracy claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-canal-version-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-canal-version-20261231.json)
