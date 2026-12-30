# Which lines inside the water map can safely be removed from the pool guard?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreline-bank-filter-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Using the outside and island edges of combined water polygons let all 201 targeted paths cross internal lines. No tested shoreline crossing opened. This checks geometry before testing actual pool walks.

## Question

Can pool symbols cross artificial seams without losing any real bank or island protection?

## Method

Compare the original packet to three alternatives. First keep only one copy of duplicate edges. Then omit fully matched seams between polygons with water on opposite sides. Finally use the exposed boundary of a valid union, keeping every invalid component unchanged. Keep coverage boxes and explicit exclusion boundaries. Leave reach membership and water selection unchanged.

Recheck the archived 201 targeted paths and all nine masks. Use independent crossings over exterior and interior rings, plus synthetic islands, coincident boundaries, tiny land gaps and partial overlaps. Include unchanged controls away from water contacts and quantify effect near real Bay pool points. Check all exposed segments against an independent reference and preserve invalid components or revert if uncertain.

Advance only a portable candidate that improves Bay paths, never opens a tested land crossing, retains coverage and matches the wet boundary. Treat unproven overlays conservatively. Record packet size and offline computation cost. Test fallback to the original with stale or missing metadata before any adoption. No runtime geospatial dependency or new user data.

## Measured

Accepted wet crossings, blocked land paths, exposed boundary retention, point proximity, packet length and build cost.

## Results

Dropping duplicate edges alone freed no targeted steps. Looking for identical edges with water on opposite sides freed 96 of 201. Taking the exposed boundary of valid polygons freed all 201, including all 40 Bay cases. We kept every invalid polygon edge and the coverage box.

Across nine regions all methods stopped 9,000 coastline probes, 8,111 island probes and 36 coverage crossings. The exposed packet retained every segment of the reference union. The synthetic island, tiny land gap and overlapping coastline also blocked all three unwanted crossings.

A separate Bay test took eight 30 m steps from each of 3,000 stored locations. Of 19,645 fully wet steps the original guard let 19,378 through. Combining valid polygons allowed all 19,645. Both guards blocked all 931 departures from wet locations into land or across a bank. The other 3,424 started outside this mask. They do not demonstrate safe movement and require a separate review.

The Bay packet shrank from 161,805 to 131,829 edges. Across all maps the count fell from 1,373,173 to 1,300,530. A repeat offline union took 10 seconds and the probe pass took 5 seconds on three workers. Two passes matched on geometry and answers.

## Physics

Polygon joins can block a random walk over continuous mapped water. Holes and narrow strips of land still require a full path intersection test. A combined map says nothing about which water bodies exchange salt.

## Prediction

The tests change no forecast fields. Artificial crossings were selected to exercise geometry and do not estimate the frequency of visible failures.

## Decision

Carry only the exposed boundary forward for independent operational replay. Require identical source geometry, a safe fallback and unchanged support for true shorelines before adopting a browser change.

## Limitations

A mapped channel does not imply a hydraulic connection. A location near a real pool does not establish how often the production renderer proposes that path. No forecast gain may be claimed.

## Reproduction

Compile the packet.rs fixture from the shoreline collection audit with rustc --edition=2021 -O. Run merge.py with a fresh output folder and compare standard output with digests.txt. Run check.py with that same folder and the native executable as its two arguments. Compare safety.json with the saved file. Repeat in a second folder.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Compared all three strategies, preserved flagged components and limited the decision to further replay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreline-bank-filter-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreline-bank-filter-20261230.json)
