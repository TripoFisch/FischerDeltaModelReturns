# Could local solar heat evaporate the missing water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-energy-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Even very favorable local solar evaporation and rain leave a change in another term when evaporation is confined to initially wet ground.

## Question

Can the observed timing of rain and any change in solar evaporation alone turn the earlier loss into the two larger April losses?

## Method

Compute extraterrestrial shortwave over a horizontal surface at the original Daymet query latitude, by day. Use the FAO solar geometry, 2.45 MJ per kilogram of evaporation and an ideal conversion of every joule into latent heat. Also allow the initial volume to cool ten kelvin with all released heat used for evaporation. Compare with the absorbed power and mean depth required. Distinguish this local shortwave experiment from a bound on all possible atmospheric energy.

Use both archived daily precipitation sources. Include a one-day timing shift in both directions and catchment area from zero to the whole mapped footprint. Compare wet-area and full-footprint maximum evaporating area. Give the weather hypothesis an advantage by taking zero earlier evaporation and unrestricted efficiency up to unity later. Test common, constant evaporation efficiency as a separate physical control. Test the loss-rate shift across both spatial halves independently.

Compare in volume per second and millimetres per day, retain the source rain support, check energy dimensions and polar-day numerical controls. Do not reassign net image loss as a pump rate and then apply a second evaporation debit.

## Measured

Report whether an unchanging nonweather removal plus rain and evaporative energy can cover all periods and how much other change remains. Identify which results depend on assumed wet area.

## Results

The first full April interval requires roughly 31–32 mm/day over its initial wet area for evaporation alone. The next requires about 41 mm/day. Giving all local extraterrestrial solar energy to evaporation permits roughly 3.54–3.56 and 3.05 m³/s, respectively.

Allow a further full day of sunlight, all heat released by cooling the starting water 10 K, independent conversion efficiencies and the most favorable source and timing of rain. The remaining spread in other removal across the three intervals is still at least 3.39 and 1.17 m³/s on the two halves.

Allowing even dry land to contribute the entire available solar energy reduces those limits to 1.35 and zero. This exception prevents a claim about all possible weather mechanisms.

## Physics

Local solar energy is insufficient under the stated wet-surface assumptions. An unmeasured change in incoming water, removal or external heat could still alter the balance.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Use energy as a scale check and avoid any fitted local evaporation multiplier.

## Limitations

No local evaporation, turbulent exchange or heat storage was measured in this archive. Advected heat, lateral inflow and any groundwater contribution remain unidentified.

The upper scenarios exclude advected heat and unobserved energy stores. The archive gives no measured evaporation to calibrate a realistic fraction.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:35:07.053591+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-energy-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-energy-20261230.json)
