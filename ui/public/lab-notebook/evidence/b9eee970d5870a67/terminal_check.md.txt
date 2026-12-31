# Terminal-flow check before opening station scores

The original relative closure test returned a failure on every Sturgeon control at node 703. This additional four-reach spur is upstream of the modeled source node. It is closed at the outer tip. There is just one outgoing moving-water term at node 703, no inflow and no assigned source. With gross equal to half the absolute outflow the test always returns 2 for any nonzero rounding remainder. The largest absolute rate was below 2.5 × 10⁻²⁰ m³/s. Every other node and every actual stored or integrated volume check passed.

Keep every original failure. Before opening new measured results register two diagnostic checks, neither of which changes the old threshold or qualifies a model.

* From the specified source 330 to Freeport, exclude the extra upstream spur from the control volume, and retain the water it delivers to 330 as a separate signed boundary. Check the same relative threshold at every node of this shorter path and every included reach. Verify the station flow against input plus the end of channel 700, signed intervening additions, storage and remaining node imbalance. This changes the surface of the control volume, never the simulated flow.
* Separately preserve the wider account. For the single closed tip with no identified external source report the absolute sum of the estimated leakage in m³ against one litre for the entire launch. Keep the original relative failure beside this absolute sensitivity. Retain the original relative check everywhere else. Compare the independent full-branch sum to the shorter section.

Reopen the existing measured support only after recording these checks. Diagnostics alone cannot change the historical boundary or establish an operational improvement.
