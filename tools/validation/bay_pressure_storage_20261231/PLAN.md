# Does local return of temporarily displaced water explain warm shallows?

The [preceding experiment](../bay_pressure_march_20261231/README.md) diagnosed a common temperature discrepancy near the San Pablo shore. It also measured substantial local mismatch between water supplied by the original forecast and transfers between our smaller pressure volumes. A transfer that goes out and returns later may carry the composition of previously displaced water. Test how much a finite memory of this water can change the result. Use only the same issued forecast. This is a diagnostic estimate of sensitivity to unresolved water, without fitting any local rate to the result.

## Scope

Keep the 31 December 2026 SFBOFS forecast and the original wet-path geometry. Evolve net upstream-donor concentrations in one group and in four vertically coupled groups. Use the same starting fields and clock for each boundary hypothesis within a window and between group counts. Recheck the uninterrupted 07:00–19:00 UTC run plus three four-hour runs initialized at 07:00, 11:00 and 15:00. Preserve the entire footprint and all masks. Use the same target definition, withholding later scalar fields from time integration. Compare temperature, salinity, both types of averaging, bias, the fraction of squared discrepancy due to its mean and the original hold and local-composition controls. Report adverse outcomes. A reduction only in one coastal zone does not justify transfer.

## Hypotheses

1. Use the local concentration at each time, as before.
2. Use each cell’s original concentration for every unmatched incoming volume. Unmatched outflow always leaves at the current local concentration. This deliberately simple external-boundary comparison takes no account of water already displaced.
3. Only in cells touching the original domain boundary, give each layer a well mixed side store. It starts empty. At most, hold a water volume equal to the change from the minimum to the maximum issued volume in that same layer and footprint during the integration window. If the direction reverses, exhaust the store before supplying remaining water at the current local concentration. Keep the original assumption at cells away from the boundary. Track retained water, returned water, untreated inflow and overflow. No direct pair or vertical transfer is added or removed.
4. Apply that finite store to every pressure volume as a stress test. Include a lower capacity of one-half of the issued excursion to test sensitivity to the amount available.

The cap corresponds to a local tidal prism over one equal plan area, assuming a connected side area no larger than the pressure volume's footprint and the same level excursion. It bounds this hypothetical test. It does not imply a real adjacent marsh has that geometry. The pressure footprint is aggregated and wholly wet. The source does not verify the existence or capacity of a side channel. The boundary mask includes open edges as well as banks. The all-volume controls deliberately include cells where there may be no real side store. The absence of an available surface heat budget precludes attributing any remaining change to thermal exchange alone.

## Safeguards

Advance all variants on the same stable clock. Cap the total fraction from neighboring and unmatched incoming water at 0.65 per step. Require nonnegative stores within capacity. Preserve signed external water and tracer ledgers to round-off including final inventory. Verify internal transfers never create new global extremes. Compare exact toy cases for full return, partial return, zero capacity, constant composition and delayed reversal. Report the fraction of unmatched inflow replaced and the total external volume that still has to be represented. If each hypothesis leaves most of the coherent thermal shift, investigate true thermal and lateral boundary conditions. Do not infer a forecast improvement against independent observations.
