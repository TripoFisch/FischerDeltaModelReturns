# Turner Cut has two ways around an island. Why is the current early?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-turner-maps-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The displayed path crosses an island. Measured flow arrives about 86 minutes later than the model. Giving the reach more water to store on each tide would push the discrepancy the wrong way.

## Question

Is the early current a misplaced gauge, a shared tidal error or too little temporary storage near Turner Cut?

## Method

Compare seven open 2026 replays at Turner Cut and nearby Delta stations. Extract paired flow and water-level changes on quarter-hours. Compare timing and size of the component with a period of 12 hours and 25 minutes. Make separate checks against velocity and neighboring station clocks.

Trace the hydraulic graph through the junction with the San Joaquin. Place the two published station coordinates on an existing DWR channel map. Compare OpenStreetMap banks with a 10 m DWR terrain grid. Treat dry land behind levees separately. Check whether water completely surrounds the island, even after narrowing every opening.

Compute the change in flow needed to explain the discrepancy. Compare its direction and size with the flow required to fill new upstream storage as the local tide rises. Hold incoming flow fixed for this diagnostic. Never adjust a clock, set a local rate or change the network.

## Measured

We matched 46,418 discharge and 55,795 water-level readings across the supported stations. Each replay required at least 75 percent coverage. Report gaps and incomplete stations separately. Check water storage against face fluxes and compare mean modeled area with the terrain and bank maps.

## Results

Across seven periods, the simulated Turner Cut current led the measured discharge by 81 to 99 minutes. The median leads at Middle River, Old River at Bacon Island, Old River at Highway 4 and Holland Cut were 27, 12, 23 and 15 minutes. The reported Turner velocity and discharge agreed within 2.5 minutes.

Measured water levels at Turner Cut led Rough and Ready Island by about 64 minutes in the first five periods and about five minutes in November. Their modeled timing difference stayed near four minutes. The discharge timing gap relative to Middle River stayed close to an hour in both sets. Verify the original clocks separately.

The two published gauge positions project to 385 and 387 metres along channel 172 after removing the lines that join it to the map junctions. Those distances agree with the existing 1,270-foot position. The temperature and sediment checks sit about 92 metres farther along. Prior tests ruled out shifting along this reach as an explanation for an 86-minute error.

The displayed line crosses 440 metres of an island on the bank map. Independent terrain checks imply 475 to 505 metres. Connected water wraps both sides of the 18 to 20 hectare island even after narrowing every water edge by 20 metres. The hydraulic graph represents just one path there.

The modeled three-reach surface area is 0.60 to 0.62 square kilometres. The mapped water area is 0.61. The terrain checks give 0.53 to 0.58 when started on the river. Starting from the CDEC location alone picked a separate low area behind the bank. Added storage filling with the local tide would contribute flow 157 to 179 degrees away from what is needed.

## Physics

The entrance geometry warrants a two-path experiment. Adding a basin that fills immediately with the tide has the wrong sign. Even using modeled local stage or Rough and Ready as alternative timing references does not reverse that finding.

## Prediction

No replacement was fitted or scored. The map and timing results give specific tests for the next hydraulic trial.

## Decision

Keep all current settings. Verify the station clock and intake, survey both sides of the island and test separate openings with a shared storage budget against the present one-path control.

## Limitations

Water on both sides of an island does not prove that both openings carry appreciable flow on each tide. The terrain grid cannot resolve sill elevations or structures smaller than its 10 m cells. The plotted channel includes junction links and differs from the length used by the solver.

No immediate flow gauge pair brackets the mouth. Rough and Ready supplied stage alone. Prisoners Point supplied neither quantity. Quarter-hours in each tide are correlated. The records do not cover the intervening seasonal clock transition.

This is an archive comparison. The fixed-frequency calculation cannot identify a unique cause, correct the source clocks or establish issued forecast accuracy. The storage test assumes unchanged inflow and immediate local filling. Delayed exchange and errors upstream remain possible.

## Reproduction

Use the linked study guide with the seven pinned water caches and recorded public source bytes. Rebuild the four reports and the map. Run the six targeted checks for timing, missing values, mass direction, bank separation and island detection.

## Record history

- 2026-12-30 · Registered before inspecting station positions, hydraulic geometry or new surrounding gauge scores. The earlier clock study identified an 86-minute median lead.
- 2026-12-30 · Fixed the seven station controls and storage convention before scoring. Added the stage-clock and map-seed checks after the initial discrepancies, then recorded the island test before evaluating whether it survived narrower banks.
- 2026-12-30 · Completed the study without modifying geometry, observations, operating settings or forecast scores.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-turner-maps-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-turner-maps-20261230.json)
