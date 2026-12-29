# Where does the Tom Paine headwater come from?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-source-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The incoming water at junction 151 was a prescribed agricultural return. Its nominal flow matched the drain at 152 exactly, but the assigned salinities often diverged sharply.

## Question

Is the small constant inflow an observation or a prescription, and how much salinity does it carry?

## Method

Read the six frozen water and source histories. Trace the attached terminals and inspect input provenance before quantifying exposure.

## Measured

Signed water, prescribed conductivity, salt proxy and timing on the original timestamps at each connected input.

## Results

The hydraulic inputs list bc_151 as a boundary flow and dicu_drain_152 as a source flow. Both point to daily DeltaCD DRAIN-FLOW records. Both corresponding DRAIN-EC series reproduced the frozen inputs exactly over the full clock and the post-launch period in all six cases. The DSS unit field reads UNIT-X. The comparisons use the model’s conductivity convention.

The two inputs each supplied 0.08495054 m³/s without a single change in any forecast. Each brought 102,756 m³ per 336 hours and 101,533 m³ over the supplemental 332 hours. Tom Paine’s named intake is a separate structure at 149 on reach 194.

For August 19 the daily load series averaged 3,432 at 151 and 419 at 152, while the real TPP station averaged 1,227 µS/cm. The September 3 values were 2,293, 353 and 1,360. The October 3 values were 1,179, 1,723 and 1,914. Reassigning just those two input labels cannot guarantee a plausible head concentration.

On October 18, November 2 and November 19 the mean assigned values at 152 rose to about 2,998, 4,279 and 5,353. At 151 they were 1,470, 2,030 and 2,620. November 19 station observations are a later supplement, with a 2,995 µS/cm mean. Neither input is a copy of the TPP station record.

The August boundary delivered 102,756 m³ against modeled withdrawals of 758,371 m³ at 151. After 2,192 changes of direction, about 46,408 m³ flowed outward from the junction into 185. In October 18 and November 2 the simulation had no modeled flow reversals at that end.

## Physics

The input provenance is established. Equal prescribed flows do not prove equal field rates. Distinct daily concentrations, historical pumping descriptions and an older drain inventory cannot establish which present waterway feeds each return or its true load.

## Prediction

These are post-launch prescribed forcing histories. They cannot be treated as contemporaneous readings of either pump or evidence of field forecast skill.

## Decision

Leave the published forcing and positions unchanged. Test the sensitivity to spatial distribution at fixed combined water and conductivity load.

## Limitations

An old agricultural drain inventory cannot establish a modern inflow rate. Conductivity is a proxy, not literal salt mass.

## Reproduction

Run tp_source.py for the original six frozen cases. The standalone hydro.inp file is absent. Inspect the embedded hydraulic cards of hist_fc_mss.h5 with tp_source_hydro.py. This verifies the daily DSS series directly against the actual water and transport archive, with no correction for a station forecast.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Recovered the missing hydraulic control cards from the published tidefile, normalized the input filenames, and matched the independent water and salinity labels against the frozen study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-source-20261229.json)
