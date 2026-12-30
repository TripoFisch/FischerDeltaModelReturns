# When is a mapped floodplain actually wet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-state-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The November simulation kept both floodplains dry. In controlled floods the banks pass water in both directions, but much of the water remains inside after the river falls.

## Question

Do the apparent holes in New Hope coincide with a solved dry floodplain, or is water present and hidden?

## Method

Compare the original static support test with cell volumes and bank levels from the reconstructed 19 November 2026 issue. Check 3DEP bank geometry independently from the static map. Drive the real floodplain solver with still water, a high pulse and drawdown, then diagnose whether water can re-enter the river or remains trapped. Include West of Snodgrass as a second block.

## Measured

Count geometric misses, active cells, exchange and water inventory. Check nonnegative storage, no volume through closed banks, mass balance to relative 1e-7 of throughput, and correct reversal at active openings. Report cells below reversibly connected sills separately. Pin the archived input and solver hashes.

## Results

Over 6,049 five-minute records the highest modeled river levels stayed at least 1.659 m below the corresponding New Hope banks and about 3.865 m below at West of Snodgrass. Both had zero bank flow and storage.

The 3,024 New Hope cells have 208 bank faces with a minimum crest of 4.155 m NAVD88. West has 75 cells and 31 faces with a minimum of 6.433 m. Both closed controls stayed dry.

The pulse wetted up to 2,684 New Hope cells and all 75 western cells above 1 cm. New Hope took in 38,513,844 cubic metres, returned 6,009 and ended with 2,670 wet cells. A separate drawdown returned 4,789,509 cubic metres. The level storage estimate below the lowest crest is 97,691,633 cubic metres.

All six 20-hour controls kept cell storage nonnegative and the relative water balance residual under 2 parts in a quadrillion.

## Physics

A low interior can retain water after exterior levels drop. Reversal requires water high enough to cross a bank.

## Prediction

No independent forecast skill comparison. No scorecard change.

## Decision

Keep bank physics unchanged. Investigate pumped drainage separately and replace the static map test for floodplain cells.

## Limitations

The November 2026 issue is a retrospective diagnostic only. No protected periods or production data are used. Fixed terrain and synthetic forcing cannot demonstrate flood prediction skill.

Bank heights use model terrain. No independent measurement of a flood or new crest survey was available.

## Reproduction

Run stages.py for all six controls and archive.py for the bank and storage audit.

The replay guide lists commands, inputs and source restrictions.

## Record history

- 2026-12-30 · Registered the question and checks before evaluating this candidate.
- 2026-12-30 · Completed the private controls and preserved the evidence and limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-state-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-state-20261230.json)
