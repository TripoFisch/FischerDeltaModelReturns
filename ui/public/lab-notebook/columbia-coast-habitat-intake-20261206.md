# Columbia coast, bar waves and fishing: source review and staged plan

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/columbia-coast-habitat-intake-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

A public-source review scopes Columbia plume and bar-wave comparisons and regional fishing habitat. SSCOFS, wave buoys, dated surveys and catch-effort records provide candidate inputs and baselines; no new wave or habitat forecast was run.

## Question

How should Columbia river outflow, nearshore return, bar waves and fishing habitat join the existing watershed model?

## Method

Review the current regional configuration, source-model interfaces and existing open issues before adding new work.

Inspect NOAA SSCOFS, NDBC/CDIP, USACE surveys, UW DART and WDFW source descriptions; separate model fields, observations and catch/effort indicators.

Scope ownership and conservation interfaces, a wave-with/without-currents experiment and species-specific habitat/presence/catch baselines.

## Measured

This is a source and implementation review, not an observational experiment. Native data coverage, station QC and held-out scores remain to be established.

The Columbia configuration includes mouth inflows from Cowlitz, Lewis, Sandy and Clackamas; it does not route those tributaries upstream. Existing issue #218 covers geometry, side waters and gauge-mouth timing.

## Results

Current SSCOFS supplies three-dimensional Columbia/offshore model fields through 72 hours. Full-field intake remains issue #215; station comparisons alone do not provide a coastal carrier.

Published Columbia ROMS–SWAN work supports testing coupled wave/current physics at the bar. A scalar wave-height adjustment from tide speed would omit relevant physics.

Clatsop Spit wave products and dated USACE surveys are priority candidates. Their native sampling, availability, datums and QC must be verified before event selection.

DART passage and WDFW/ODFW creel data can inform timing and catch-effort baselines, but neither supplies pixel-level bite probability.

Created scoped work items #263 for nearshore/bar waves and #264 for regional fishing habitat, linked to existing intake and geometry tasks.

## Physics

Declare estuary, mouth and coastal ownership, signed exchanges, vertical support and surveyed geometry. Test wave-current interaction and retain outflow for possible return rather than deleting it at the mouth.

## Prediction

No new coastal, wave or fish prediction was evaluated. Baselines and held-out event/year/reach comparisons are specified before implementation.

## Decision

Repair current regional geometry and display first, then admit bounded SSCOFS fields and independent observations, test the conservative coastal join, run the bar-wave comparison and build sourced species habitat layers through the existing fishing interface.

## Limitations

Reviewed metadata is not a downloaded, quality-controlled dataset. Candidate buoy deployment and usable intervals remain unverified.

Significant wave height is not maximum wave height or a crossing recommendation. No fourteen-day wave skill is claimed.

Habitat suitability, seasonal presence and catch per effort require distinct evidence and scores. Bay species coefficients are not transferred to Columbia.

## Reproduction

Read the retained design note for primary source links, issue links, intake requirements, validation cohorts and implementation order. No outside messages were sent.

## Record history

- 2026-12-06 · Completed the requested public-source review and scoped follow-up work. This record is an intake decision, not a completed coastal/wave/fish simulation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/columbia-coast-habitat-intake-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/columbia-coast-habitat-intake-20261206.json)
