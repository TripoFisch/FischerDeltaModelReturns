# Can a visitor check the measurements and the competing model for every region?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/report-card-audit-20261227.html) · Forecast verification · 2026-12-27 · completed

All nine revised regional cards opened in Chrome and Edge. Each separated actual forecast results from historical replays.

## Question

Can a first-time reader find the measured quantity, station coverage, error, fair comparison and current limits for each of the nine regions?

## Method

Use the released 2.1.1 site and the archived Delta comparisons through review 31 as controls. Keep calibration trials and the seven historical solver configurations in the notebook and release notes. Use the same measurements, units and comparison clocks.

Check each regional summary against the station tables, including unsupported sites, matched competitors and the separate last-reading test. Open the generated site in a desktop browser and verify the published notebook, evidence links and current pages.

## Measured

Nine regional cards, counts of measurement rows, dated sources, eligibility for direct comparison, version history placement and broken links. No model parameters change.

## Results

All nine revised regional cards opened in Chrome and Edge. Each separated actual forecast results from historical replays.

The two desktop browsers exposed 278 station rows from the dated checks, 154 daily summary rows including gaps, and 39 complete station records with 14 errors each.

The site passed 32 tests. The viewer passed 62 tests and type checking. The seven development steps now appear together on the release page.

## Physics

No physical change is proposed.

## Prediction

No skill change was inferred.

## Decision

Use the visitor view for errors, fair comparisons and current limits. Keep the development record in the release notes and the selection record here.

## Limitations

These checks test what the page reports. They do not measure visitor comprehension or independently verify the field data.

The local browser audit checks the rendered output. Availability on the deployed site is verified separately.

## Reproduction

In the website checkout run node build.mjs and node --test *.test.mjs from site. In the model checkout run npm run check and npm test from ui. Follow the attached audit for the manual checks.

## Record history

- 2026-12-27 · 27 December 2026. Plan recorded before evaluating the revised public report. The earlier scorecard had displayed selected development checkpoints alongside the measurements.
- 2026-12-27 · Verification completed on 27 December 2026 UTC. Use the visitor view for errors, fair comparisons and current limits. Keep the development record in the release notes and the selection record here.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/report-card-audit-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/report-card-audit-20261227.json)
