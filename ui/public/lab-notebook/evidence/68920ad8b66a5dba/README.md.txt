# Feather River temperatures at the Afterbay junction

**Keep the existing forecast.** Reconstructing the two releases helps account for water. It did not improve prediction of how warm that water would be. This study tested the mixed outlet and both downstream sites on the same days as the [prior exposure audit](../bay_habitat_path_20261229/README.md). It did not issue a forecast. No matched independent issued water-temperature product was available.

## What the additional meters resolve

The low-flow channel receives the hatchery release as well as the fish barrier discharge. It joins water released from Thermalito Afterbay above FTA. In summer 2024 the reported total release differed by 3.16 m³/s on average in absolute value from the sum without the hatchery. Adding that separate branch cut the disagreement to 0.18 m³/s. In 2026 the corresponding errors were 3.17 and 0.34 m³/s. The total may itself use the same discharge records. This is an accounting test. It cannot tell us how fast water moves.

In 2023 even the complete sum missed by over 10% for 181 of 1,897 hours. During the largest gap the total was 167.98 m³/s and the three recorded sources summed to only 72.57 m³/s. The usual two paths alone should not be assumed sufficient at every release condition.

## Forecast error

Values are root mean square errors in °C. Columns give the full 14 days, then day 14 alone. Equal weight per available gauge, launch and forecast day. Overlapping predictions share target dates.

|Season|Scored gauge-days|Old model|Outlet test|Last reading|Old day 14|Test day 14|Last day 14|
|---|---:|---:|---:|---:|---:|---:|---:|
|2023 selection|1,638|1.421|1.415|1.842|1.489|1.552|2.371|
|2024 development|1,638|0.809|0.955|1.078|0.800|1.007|1.159|
|2026 new branch data|1,424|0.781|0.828|1.014|0.985|1.094|1.326|

None of the 30 branch estimates beat the existing FTA temperature error in any of these seasons. The selection from 2023 held the inferred return temperature and low-branch flow, then sent half the change onward. The new 2026 inputs were acquired after [selection](chosen.json). The downstream truth and the target dates had already been studied. There is no claim of a fresh forecast competition.

## Five warm, high-flow days

During June 16–17, 2024, the mean temperature at the upstream riffle fell by 0.45°C relative to the preceding week. At FTA it rose by 0.83°C and at Gridley by 0.36°C. During June 15–17, 2026, it rose at all three sites, by 1.00, 0.47 and 0.54°C. Neither period demonstrates a particular operating action. The 2026 observed Gridley flow also averaged about 50 m³/s above the recorded release during the three days. This discrepancy needs a gauge and travel-time check.

The original joint screen missed 42 of 43 forecast opportunities and produced one false alert. The outlet test missed 40 and produced nine false alerts. Both caught June 17, 2026. The test also caught June 17, 2024. Its earliest successful alert was two days ahead. Fifteen pairs in 2026 covered just three target dates. Four of the five target temperatures were within 0.3°C of the 20.5°C screen. No biological conclusion follows from which side they fall on.

Replacing the FTA forecast with its later measurement reduced apparent Gridley error from 0.823 to 0.314°C in 2024 and from 0.791 to 0.150°C in 2026. These are hindsight diagnostics. Common weather and shared model errors can also create that dependence. The needed evidence is actual temperature at the Afterbay outlet, its intake and the exchange with stored water.

See [methods and evidence](methods.md), [forecast rules](design.md), [reproduction](reproduce.md), [input checks](receipts.json) and [the final transfer record](evaluated.json).
