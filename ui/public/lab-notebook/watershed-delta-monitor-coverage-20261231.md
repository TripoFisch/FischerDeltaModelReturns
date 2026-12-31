# Recover measured conductance without changing the Delta solution

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-monitor-coverage-20261231.html) · Delta forecast verification · 2026-12-31 · completed

Both versions accepted 17 previously unscored conductance stations. They added 1,683 forecast records apiece and matched the same 65 early measurements. All 15,010 older forecast rows stayed identical. This verified future coverage only.

## Question

Can both Delta field versions score the 17 newly recovered instruments without moving predictions, using observations as new forcings or changing published comparisons elsewhere?

## Method

Freeze the independent test and full raw measurement receipts first. Restrict new station records to the 17 DWR instrument identities with valid prior readings at known locations and matching channel identity on both archived Delta branches. Keep the existing analysis disabled. Do not change any forcing fields, score definitions, optional analysis settings, numerical code, public comparison rules, existing cycle or stored forecast.

Make measurement-only mappings opt-in and region-configured. Use the verified named channel and a fixed proximity check on every issue. Check that the assigned point is valid in its own geometry. Reject duplicate, invalid, absent, disconnected, wrong-unit, unsupported or distant matches without relocating a gauge. Avoid a fallback to the nearest branch. Group fresh meter requests using the existing adapter, with no duplicate request for a series already covered by another role.

Test isolated fetch scheduling, no duplicate intake of existing series, map eligibility, channel identity, supported field, source unit and measurement presence. Reproduce both forecast ledgers from the unaltered native archive on a private mixed-quality store. Verify exactly 17 added EC sites per branch, unchanged older points, valid forecast paired receipts and stable clock handling. Include a no-configuration control and check the runtime seams, region portability and existing ledger, forecast and fetch tests.

Require every technical guard before recommending the registration change. Keep source, reporting and study code separate. Retrospectively received observations may diagnose meter support and let the field readers exercise pairing. They cannot establish a nominal-time forecast, create a past official score, or demonstrate a numerical improvement. Do not promote the exploratory correction.

Place verification coordinates with the existing station observations in overlays.toml. Leave the hydraulic catalog in dsm2.toml untouched. Repeat the rehearsal against the same inputs and compare earlier and current archives, ledgers and hydraulic inputs before release.

## Measured

Recovered source records, prior coverage, eligibility, per-version station counts, forecast field identity, checks on duplicate stations and unsupported observations.

## Results

Registered after tracing a disabled legacy analysis feed and confirming 17 sensor records and their assigned channels. The 06 UTC study was sealed before any runtime candidate changes.

The CDEC adapter accepted 1,994 readings across 17 sites. The most distant assigned sensor was about 298 m from its mapped position. One former candidate without conductance data was excluded.

The 01:15 UTC archive retained all 9,169 original default predictions and 5,841 original alternate predictions. Each version gained 17 sites with 99 points each. Both paired with the same 65 observations, including every added site. The independent 06 UTC supplemental experiment regenerated its original hashes.

The pre-change issue predates the 05:14:19 UTC observation retrieval. The test made no public receipt. No accuracy claim follows from this coverage check. A private disposable store was used and no new observation was passed to a forecast.

Moving registration to the station observation catalog preserved the full isolated report. All nine hydraulic geometry files retained their earlier bytes and every other region continued without any new registrations.

## Physics

The 17 instruments sit on known Delta channels. Local readings can test channel-scale concentration, but the match is invalid when the assigned branch is missing, too far away or has no field. Collecting a measurement for later verification does not authorize applying its value inside a forecast.

## Prediction

An explicit observation-only list should recover all 17 missing channels on both versions, preserve existing forecast and station records, and add no unsupported sites. Beldon Landing has no event conductance sensor 100. Exclude it. Neither the higher count nor a successful technical test implies a forecast accuracy gain.

## Decision

Retain observation intake and registration of future checks. Leave analysis disabled and keep the numeric forecast untouched. Never backfill the earlier public issue from this rehearsal.

## Limitations

DWR station availability can change over time. Local conductance is an imperfect observation of a channel mean. The matching and technical checks use a single private pair of publication archives.

## Reproduction

Use new disposable observation and forecast stores on the compute machine, with read-only access to the archived field pair and the verified station snapshot.

See the reproduction procedure and technical count report. The independent study records DWR sensor positions, prior clocks and controls.

## Record history

- 2026-12-31 · Registered the explicit monitoring change after the 43-site forecast study was sealed and before editing acquisition or scoring.
- 2026-12-31 · Verified two disposable ledgers and the independent study hashes. Retain checks on new issues only.
- 2026-12-31 · Before the release handoff, separate optional observations from the files that identify hydraulic geometry. Repeat the full rehearsal and require the same report and byte-identical geometry inputs.
- 2026-12-31 · The isolated observation registration returned the same report and all nine hydraulic geometry inputs were byte-identical. The original issue and its paired experimental lock remain unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-monitor-coverage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-monitor-coverage-20261231.json)
