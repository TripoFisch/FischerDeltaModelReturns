# Are the archived pool outlines safe as geographic masks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondoutline-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Franks Tract and Discovery Bay fail as station masks. Closing the displayed pieces independently does not recover the original water footprint.

## Question

Can a thermometer be put inside the wrong storage pool by using individually simplified map edges without checking whether the boundary closes?

## Method

The six archived map outlines describe water bodies intended for display. Some retain loose edges. Odd endpoint degree can leave a parity ray from a distant point with one crossing. The first instrument audit put Mallard Island inside Franks Tract despite a 23 km gap.

## Measured

Six stored pool outlines, 6,963 water sample points and exterior ray probes between successive edge latitudes.

## Results

Registered before comparing these estimates.

A source crossing count falsely marked 20 of 312 exterior probes wet near Franks Tract and 3 of 418 near Discovery Bay. The outlines have eight and six unmatched endpoints respectively.

Retaining only closed loops kept 6 of 1,500 Franks Tract samples and 296 of 645 Discovery Bay samples. Closing each piece separately under a single odd-crossing rule retained 1,374 and 376 respectively.

The other four mapped pools passed the exterior and 99% sample coverage checks. The visualization uses its own exterior-ring convention and needs a separate test.

## Physics

Sampling a water body's interior from connected edges requires a closed boundary. A single unmatched piece can make the side of a ray matter even well outside that water body.

## Prediction

This checks the suitability of stored outlines as geographic masks. It does not test hydraulic flow or the final rendered pixels.

## Decision

Reject both shortcut reconstructions and test the geometry consumed by the viewer.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Published sample points were selected using unsimplified geometry. They test the stored representation, not an independent shoreline survey.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_pondoutline.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:33:17.198387+00:00.
- 2026-12-30 · Reject both shortcut reconstructions and test the geometry consumed by the viewer. Recorded at 2026-12-30T16:41:06.067152+00:00.
- 2026-12-30 · Pinned the measured outlines, generator and browser consumers to their exact source when the audit ran. Repeated the analysis from the snapshots and verified identical results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondoutline-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondoutline-20261230.json)
