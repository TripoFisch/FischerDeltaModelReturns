# Can independent geometry checks cover all mapped pools without changing shorelines?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreline-invalid-parts-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Dropping an entire water polygon because one part crosses itself removed 10,373 real pool positions from the independent audit. The browser retained these positions. Counting rings directly and repairing each polygon by structure both matched the browser away from exact boundaries.

## Question

Do the 10,373 non-Bay point discrepancies arise from missing flagged components, and what is a defensible way to audit them without moving land?

## Method

Keep all source masks and real guard edges unmodified. Compare the valid-only union to three diagnostic alternatives. Check the exact archived starts using the original rings directly with odd-even containment and separate holes. Then compare polygonal make-valid linework and structured repair separately. Preserve every unsupported point, all regions and exact browser membership. Keep zero-area remnants separate.

Add independent probes on both sides of invalid edges and at repeated vertices, classify boundary ambiguity separately, and inspect any missed true shore. Require complete agreement on classified point interiors to adopt a diagnostic method. Test both valid and self-intersecting synthetic holes and islands, tiny slivers and multipart contacts. Report failures without applying any simplification.

Check that original invalid edges remain in the chosen browser packet. Evaluate newly accepted and original supported pool paths near invalid pieces separately. No region, worker or live dataset may be modified for this audit.

## Measured

Point agreement, wet areas lost through omission, ring classification near boundaries, synthetic and actual disagreements, protected edges.

## Results

Rechecking all nine maps found 885 disputed pool positions on the Mississippi, 5,314 on the Rhine and 4,174 in Venice. Both direct ring counting and structured repair matched the browser for all of them. We tested 5,820 more positions on opposite sides of flagged edges. Repairing linework alone created 12 extra wet classifications near New York.

Direct counting and structured repair disagreed with the browser at 77 and 90 exact or near-boundary positions respectively among 129 repeated vertices. The synthetic hole and sliver tests showed no disagreements away from the boundary for these two methods. Keep exact boundary classifications separate.

The browser retained all 307,060 edges of the 30 flagged parts. Among the five affected maps 99,586 of 3,225,327 original accepted steps and 125 of 6,294 newly admitted steps came within 0.0003 degrees of those lines. None touched or crossed them. Geometry and path results were identical on repeat.

Structured repair added about 6,455 square kilometres to the diagnostic union that had omitted entire flagged parts. This measures an audit omission. It does not describe new water or forecast coverage.

## Physics

Discarding an entire outline can remove most of a basin when a very small section is ambiguous. A repaired polygon still does not establish a real tidal connection.

## Prediction

No forecast fields, shoreline files, real map edges or worker code changed.

## Decision

Use independent ring counting to check point interiors and structured repair as a sensitivity test. Keep boundary cases flagged. Reject the valid-only subset as a regional coverage reference. Retain original protective edges.

## Limitations

The browser cannot establish shoreline truth. Ring parity and geometry repair are competing ways to interpret an ambiguous input. No change to real geometry or forecasts is implied.

## Reproduction

Prepare the Bay pool support atlas, bank packet and paired native walk directories. Include the shoreline bank filter and collection audit script folders in PYTHONPATH. Run control.py then audit.py with the parent directory containing atlas and walk and a fresh invalid directory. Compare invalid/report.json to the saved report. The scope includes the same archived seeds and two walk sequences.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified the omitted positions with three alternatives and independently tested all flagged edges against replayed movement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreline-invalid-parts-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreline-invalid-parts-20261230.json)
