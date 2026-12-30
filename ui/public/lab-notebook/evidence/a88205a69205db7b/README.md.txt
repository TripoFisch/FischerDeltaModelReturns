# Why is Turner Cut reversing too soon?

Changing the island geometry and assigning surface area from the mapped shoreline cut flow error from 43.33 to 39.30 cubic metres per second. The model still sent water the wrong way on 144 of 278 readings during the rising pulse. We kept the current model. This directory records four successive plans and seven questions. Each plan preceded the corresponding calculation.

## Pressure at the junction

[Plan](protocol.md) · [Results](table.txt) · [Pressure solver](pressure.py)

The [earlier network method](../delta_turner_transient_20261230/README.md) fixes the comparison clocks, flow sign, geometry, opening weights, surrounding hydraulic response and observation filters. The seven starts from August through November supply 9,293 Turner flow readings. Flow errors are in cubic metres per second. Relative stage errors are in metres after removing the mean error for each start. Timing is the median absolute difference in minutes of the paired 745-minute components. Rising and retreat columns refer to the modeled October 18 source pulse and show sign disagreements and gross absolute flow relative to observations. These development replays use historical water inputs and cannot demonstrate issued forecast skill.

The first control retains the original geometry. The second divides the current around the island with the original water inventory. For each, zero added head must reproduce the previous station summaries within numerical precision. Take the incoming discharge-weighted average of squared speed divided by twice gravity at 26. Speeds use end flow divided by volume per unit length. Suction adds this head to the driving difference from 140 to 26. Stagnation subtracts it. Approach adds the incoming energy at 140. Recovery takes the difference. Passing and blocking use only the through current shared between 25 and 30. Wake and delayed use the positive and negative pressure versions with a relaxation time of one mean width divided by the passing speed. A reversal resets the memory. Do not interpret these pressure limits as estimates of actual entrance losses.

Even if each reading could choose any flow between the smallest and largest of the nine results on its geometry, at least 145 of 278 rising directions would still be wrong. This optimistic bound uses measurements after the fact.

## Where the water goes at high tide

[Plan](banks.md) · [Surface areas](footprints.json) · [Results](banks.txt) · [Solver](banks.py)

The [archived terrain and station sources](../delta_turner_maps_20261230/README.md) include the Delta elevation grid and independent shoreline. Use one fixed wet cell nearest the USGS coordinate, four-neighbor connectivity, nearest trace ownership and distances of 300 and 600 m. The terrain calculation uses 5 cm level steps between zero and four metres NAVD88. Integrate linear interpolation of surface area to give incremental water volume. Low basins acquire incremental area only after a path opens. No retained pools or filling delays are inferred.

Mapped uses a constant shoreline area. Fixed uses terrain at the mean simulated level. Inner, river and joint use the changing terrain surface on 172 through 174, on 25, 26, 27 and 30, or on all seven. For each changed channel subtract the original simulated volume increment from the proposed increment and divide equally between the two endpoints. Use the mean-level surface for the linear response of storage to additional pressure. The matrix adjustment updates all affected endpoint contributions together at each solve. Reconstruct gauge flow with the matching change in end storage rates. The static geometry response is linearized and original operation schedules stay fixed. The largest perturbation was below 7 mm. Changing just river storage helped and changing just inland storage hurt. Applying both erased the gain.

Both tables report wins and largest ratios of pooled error first against original and then against the matching geometry. A lower error alone cannot pass the direction and gross passage requirements. Each date JSON retains all station scores including missing support.

## Where to look beyond the island

[Ranking plan](leverage.md) · [Ranks](leverage.txt) · [Sampling plan](sections.md) · [Cross sections](sections.txt)

For one tidal frequency solve for the change of complex discharge caused by a fractional increase in each reach's drag, inertia or storage. With incidence B, admittance Y and nodal storage C, the pressure operator is B Y B-transpose plus i omega C. Drag and inertia act through minus Y times the impedance increment times the original current. Storage acts through half the derivative of original oscillating volume at each end. Use the transpose of the operator for the gauge response and verify every column against direct solutions. Project the reconstructed response onto each gauge's paired flow errors and divide by total squared error with the sign reversed. The reported values approximate percent error reduction per 1% perturbation. A direction of minus one denotes reducing the quantity. All 553 channels contributed to the solve. Only 551 had numeric identifiers eligible for ranking.

The three early starts set rankings. All four later starts had previously been studied. Each family reports five priorities followed by its best local reach, which can repeat. The next test checked the three leaders against fixed sections at three terrain levels. Each trace length enters the ratios along with the mean of inverse section area for inertia, surface width for storage and the Manning resistance factor for drag. Preserve the original wetted perimeter correction relative to a rectangular section. A ratio above one implies a larger term. All three proposed directions lacked consistent geometric support. The survey test overrules the ranking for making a physical change.

## Reproduce

The three review scripts need only Python. The other scripts use the [previous replay environment](../delta_turner_transient_20261230/README.md), including its verified W and X inputs and native module. INPUT contains the trusted extract.zip and dem.zip used by the [terrain workflow](../delta_turner_maps_20261230/README.md). No raw records are included. The seven replays in each family, terrain areas, channel ranking and cross sections were repeated with matching files.

```sh
D=tools/validation/delta_turner_pressure_20261230
python -I "$D/review_cut.py" | cmp "$D/table.txt" -
python -I "$D/review_banks.py" | cmp "$D/banks.txt" -
python -I "$D/review_leverage.py" | cmp "$D/leverage.txt" -
export PYTHONPATH="$PWD/$D:$PWD/tools/validation/delta_turner_transient_20261230:$PWD/tools/validation/delta_turner_maps_20261230:$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pytest -q "$D/test_banks.py" "$D/test_pressure.py"
out=$(mktemp -d)
python "$D/footprints.py" "$INPUT" "$X" "$out/footprints.json"
for d in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python "$D/compare_cut.py" "$W" "$X" "$out" "$d"
    python "$D/solve_banks.py" "$W" "$X" "$out" "$d" "$out/footprints.json"
done
python "$D/leverage.py" "$W" "$X" "$out/leverage.json"
python "$D/sections.py" "$INPUT" "$X" "$out/sections.json"
for f in "$out"/*.json
do
    cmp "$f" "$D/$(basename "$f")"
done
```
