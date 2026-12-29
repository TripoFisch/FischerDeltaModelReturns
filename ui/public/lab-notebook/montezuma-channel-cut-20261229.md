# Can we put a junction inside Montezuma Slough without changing its tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-channel-cut-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The inserted node conserved water exactly, but the full-grid solution changed by more than the preregistered numerical tolerance. A repeat with the original single reach stayed identical.

## Question

Does promoting an existing interior section to a node preserve every measured position and the water budget?

## Method

Split the hydraulic reach at existing interval boundaries, preserve all original water and operating rules, and compare five-minute controls before introducing storage.

## Measured

Maximum monitored stage and flow deviations, water continuity and original initialization on the two archive families.

## Results

Sturgeon reproduced the original paths at all twelve monitored positions and all 4,032 and 3,984 five-minute output times when the reach stayed intact. Neither prescribed stage nor the two recorded gate settings changed.

At the nearest interior section the maximum differences were 0.00117 ft and 154.30 ft³/s on October 3, then 0.00031 ft and 80.32 ft³/s on November 19. National Steel itself differed by at most 2.06 and 1.14 ft³/s. The largest discharge shifts occurred at the remote Martinez open boundary even though its level was identical.

Both copies of the new joint had identical instantaneous flows throughout both windows and warm-up. Water depth in the reach stayed above 10 m. Moving the split one more interval downstream also failed, with peak differences of 156.91 and 107.37 ft³/s.

## Physics

The original cross sections, midpoint integration and water balance survived the split. Unexplained differences elsewhere in the network prevent attributing a regional change to added storage alone.

## Prediction

No forecast improvement is claimed. The original identity test failed twice. The remaining four starts did not qualify for this test.

## Decision

Withhold a full-network attachment. Probe numerical convergence and local response with identical prescribed ends in a separate study.

## Limitations

A hydraulic identity does not prove that splitting a transport grid leaves salt transport unchanged.

## Reproduction

Use the path_water.py environment. Run channel_cut.py with arguments 1 oct03 nov19, then 0 oct03 nov19 and 2 oct03 nov19. Run channel_cut.py collect. The zero case does not split the reach.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The first split missed the identity limit on both geometries. The original control repeated exactly. The second internal section also failed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-channel-cut-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-channel-cut-20261229.json)
