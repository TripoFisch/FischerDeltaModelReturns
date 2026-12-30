# Could a sediment-free assumption upstream explain unusually clear modeled Turner Cut water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-turner-supply-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All 3,450 Turner Cut values outside earlier bottle support were below the minimum of 2 mg/L. Two upstream tributaries delivered fresh water with no sediment prescribed.

## Question

Which sources and first branches actually deliver water to Turner Cut, and do the ungauged tributaries merit a sediment trial?

## Method

Use the approved water networks, source assignments and exact monitoring periods, never any new constituent or benchmark period.

## Measured

Trace water to the first branches, compare modeled and observed flows where available, and measure actual positive discharge at sources assigned zero suspended load.

## Results

The Calaveras and Mokelumne passed the screening criterion, but the more distant Cosumnes did not pass on both starts. These volumes count modeled external ports only. The sea boundary is separate.

Across three starts the first branch tracer placed about 76% of the water reaching this station through channel 30 when modeled concentrations were below 2 mg/L. The same arm supplied about 75 to 76% at periods inside the historical range.

Modeled and observed discharge signs disagreed on 291 of 1,115, 320 of 1,216 and 293 of 1,073 paired low-concentration quarters. The water direction is a material uncertainty.

An initial inventory assumed all facility nodes were numbered. It stopped on a compound identifier. The corrected inventory retains the volumes, records only numeric node identifiers and checks this case independently.

## Physics

The Calaveras connection was about 7.9 km by the shortest channel path. Positive flow averaged 1.44 and 2.70 cubic metres per second on the two November starts. The Mokelumne connection was about 42.8 km away and supplied 5.0% and 3.1% of modeled positive external discharge. Neither nominal loading proves what arrived at Turner Cut.

## Prediction

At optical quarters below the historical minimum, the channel means were 0.62, 0.51 and 0.74 mg/L by start. The shortfalls against the sensor-derived estimates averaged 2.90, 5.06 and 3.78 mg/L. No forecast change was evaluated.

## Decision

Keep the possible missing river load separate from evidence of actual dilution. A source perturbation needs its own trial. Preserve the original configuration.

## Limitations

Hydraulic flow sign and path proximity cannot establish actual sediment concentration. Historic optical readings remain indirect and may be affected by position.

Only hydraulic connectivity was screened. The separate, registered inlet response study has no results.

## Reproduction

Use the trusted water and control archives from the earlier sediment memory study. Set W to the water folder, OBS to the frozen optical archive and MODEL to the original pinned control simulation directory. Use a new output file in private scratch.

Use the same environment as the detector comparison. Put tools/validation/ssc216_old_routes_20261230 and tools/validation/ssc216_turner_sediment_20261230 on the Python import path. In the latter directory run python -B -m pytest -p no:cacheprovider -q check_commitments.py then python -B commitments.py "$W" "$OBS" "$MODEL" "$OUT/inputs.json". Compare with the archived inputs.json.

## Record history

- 2026-12-30 · Registered before evaluation at 17:29 UTC.
- 2026-12-30 · Inventory closed at 17:34 UTC. No source changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-turner-supply-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-turner-supply-20261230.json)
