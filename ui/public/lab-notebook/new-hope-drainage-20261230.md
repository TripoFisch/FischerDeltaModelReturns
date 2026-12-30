# Where does stored water go after a levee spill?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-drainage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Four farm returns near New Hope already supply river water while the simulated floodplain is dry. Assigning them to flood pumps would risk counting water twice.

## Question

Can a measured drainage route be connected without counting the same returning water twice?

## Method

The district reports three stations draining to the Mokelumne and one to Beaver Slough. Compare this physical network with the solver's mapped links, current agricultural returns, stage control and the earlier controlled drawdown test.

## Measured

Check signed drainage at the receiving bank nodes in the archived November run, the provenance of any imposed returns and whether they directly withdraw the equivalent volume from the correct ground cells. Calculate an order-of-magnitude minimum discharge required to remove simulated residual storage over one and fourteen days. Treat these as arithmetic demands only.

## Results

The reclamation district report describes three stations draining toward the Mokelumne and one toward Beaver Slough. No pump operating series was established.

Four modeled agricultural returns at nodes 257, 260, 262 and 274 supplied 1,305,996 cubic metres over 21 days, averaging 0.720 cubic metres per second. Overbank storage stayed zero throughout.

Removing the controlled pulse residual in isolation would require an average 445.69 cubic metres per second over one day or 31.84 over 14 days.

## Physics

An imposed agricultural return cannot by itself establish a withdrawal from a flooded cell.

## Prediction

No independent forecast skill comparison. No scorecard change.

## Decision

Withhold pump routing until intakes, outlets and operating records are verified. Reconcile imposed returns and conserve water and transported mass before enabling it.

## Limitations

The November 2026 issue is a retrospective diagnostic only. No protected periods or production data are used. Fixed terrain and synthetic forcing cannot demonstrate flood prediction skill.

These rates are arithmetic demands. They do not estimate installed capacity or imply any correspondence between the four nodes and four pumps.

## Reproduction

Run returns.py against the same hydraulic cache after the controlled stages. Compare with the district report linked in the replay guide.

The replay guide lists commands, inputs and source restrictions.

## Record history

- 2026-12-30 · Registered the question and checks before evaluating this candidate.
- 2026-12-30 · Completed the private controls and preserved the evidence and limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-drainage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-drainage-20261230.json)
