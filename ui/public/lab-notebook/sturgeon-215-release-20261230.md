# Does 2.1.5 preserve the measured comparisons and earlier experiments for all nine regions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-215-release-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

All nine report cards retained their previous measurements. All 2,939 earlier experiments retained their evidence.

## Question

Will every earlier result and its supporting files remain available when the new water quality and floodplain code ships?

## Method

Compare the 2.1.4 notebook inventory and the overnight checkpoint with the assembled source. Check the regional scorecard against the previous one and the versions in both language packages, the UI and their locks.

## Measured

Count regions, notebook entries and evidence citations. Compare the bytes of each cited file and the structured scorecard contents.

## Results

The 2.1.4 baseline had 2,635 records. The research checkpoint added 304. Before appending this release check, all 2,939 earlier records, 53,686 citations and 17,977 distinct attachments passed the identity checks.

The nine published region identifiers matched the configuration. Only the release number changed in the scorecard data. The forecast horizon report agreed with the companion website. The five Rust packages, two Python distributions and browser package all identify 2.1.5.

The workspace compiled. All 83 focused tests covering release safeguards, solver publication, alternate versions and the Delta issue cutoff passed.

## Physics

A package comparison cannot select a hydraulic, transport or ecological method.

## Prediction

Existing scores keep their original forecasts, stations and dates. No new forecast is graded here.

## Decision

Keep the measured comparisons intact and carry the source forward to separate installation and live checks. There is no new forecast verdict for 2.1.5 yet.

## Limitations

An unchanged historical score cannot quantify the effect of new source code. Installation and live cycle verification are independent checks.

## Reproduction

Export ui/public/lab-notebook/manifest.json from the two revisions listed in the plan. Run compatibility.py with --initial, --checkpoint and --website pointing to the first file, second file and companion website checkout with site/dist built.

## Record history

- 2026-12-30 · Registered the release comparison before evaluating the 2.1.5 package.
- 2026-12-30 · Checked the regional comparison and the complete earlier notebook on the build guest. The final inventory includes this additional release record.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-215-release-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sturgeon-215-release-20261230.json)
