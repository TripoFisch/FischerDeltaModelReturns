# Can the browser select the right banks for each map and keep working with older cycles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreline-browser-guard-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

All nine built map pages transferred the intended shoreline edges to a browser worker. Only the four maps with better movement downloaded an edit. The other five retained their original edges.

## Question

Will the built viewer load only the tested bank edits, keep the original guard on failure and deliver the correct edges to a network worker?

## Method

Integrate the four successful edits from the paired walk using their complete unmodified source and output identities. Keep the other regions, original map assets, archived historical tests, reaches, physics and all sample locations unchanged. Make edits optional and region independent, limited by input identity. Ensure an optional download cannot stall normal use indefinitely.

Build locally. Exercise the production packet creation, selected asset retrieval, application and transfer with regional display inputs and compare each digest to the walk receipts for the four accepted and to the original for the remaining five. Exercise stale, unavailable, malformed and delayed files. Test a changed map. Repeat under a real headless browser if available. Confirm there are no unexpected asset loads or mutation of the input file.

Require safe fallback and no packet mismatch. Run UI tests and type checks plus the local production build. Record failures and defer if the compiled viewer cannot load the correct file or changes the projection, hydraulic or tracer path. Check the real viewer page path and region subdirectories separately.

## Measured

Browser input and output fingerprints, per-map loads, fallback packets, build results and test totals.

## Results

The Bay, Columbia, New York Harbor and Rhine each requested exactly one matching edit. Their workers received 131,829, 40,269, 37,999 and 575,182 edges respectively. Browser digests matched the tested packets. All five unchanged regions requested zero edits.

The generic Bay page and the regional Bay page produced the same packet. Missing, unreadable, stale and stalled edits returned all 161,805 original Bay edges. A changed coastline skipped the asset request and transferred the exact new unedited geometry. The optional request expires after three seconds.

Chromium loaded the local viewer bundle, transferred the packet into a test worker and instantiated the real WebAssembly bank guard in all 15 cases. A second pass produced identical receipts. The four packaged files matched independently regenerated files. All 87 Node tests passed. The production UI build succeeded and the type checker reported no errors or warnings.

## Physics

Only the edges protecting ambient pool symbols are affected. The water mask, channel paths, pool samples, release coordinates and numerical model remain unchanged.

## Prediction

These were offline browser checks with archived geometry, a minimal cycle index and a receiving worker fixture. A live forecast and external basemap services were outside the test.

## Decision

Keep the verified four-region update in the local viewer. Other maps and unmatched historical cycles retain the full original guard. No deployment in this study.

## Limitations

The original two-seed geometry replay established coverage under the archived sample positions only. Testing viewer plumbing does not establish a forecast gain.

## Reproduction

Follow the offline browser guide with the matching geometry receipts. Compare the compiled viewer output and both repeated browser runs to chromium.json.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Integrated the successful packets and tested safe behavior for unavailable or changed inputs. No model state changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreline-browser-guard-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreline-browser-guard-20261230.json)
