# One instrument kept reporting

Two studies registered December 28, 2026 UTC, following the [gap in the joint record](../bay_thermal_consensus_20261228/README.md). This is a known July disagreement used to test a diagnostic, with no independent incident to validate it. We required continuous evidence at the instrument that kept reporting, a large jump at the returning one, renewed agreement in timestamps and sustained disagreement in temperature. If either instrument moves abruptly during that check, the rule abstains.

The new check pointed to the uninterrupted USGS temperature at 54 of 65 differing pairs. The first 11 lacked sustained evidence. Both sources were flat during 30 of the 54 indications. No other instant selected a replacement. No paired history qualified by receipt time. Reversing the source order or changing observations after the decision gave the same choices. Both missing and both changing together gave no selection.

Only the July 15 start at 08 UTC changed in the historical 142-start development panel. The table gives daily mean temperature RMS in °C. Each common day required 18 exact hours. CDEC started the following comparisons. The USGS-start results were unchanged.

| Target | Days | Latest CDEC | Prior mean | Use the uninterrupted reading on warning | Week two, latest → trial | Day 14, latest → trial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CDEC | 1,393 | 2.046 | 1.615 | 1.382 | 2.248 → 1.608 | 2.29 → 1.67 |
| USGS | 1,393 | 1.899 | 1.412 | 1.128 | 2.102 → 1.402 | 2.13 → 1.46 |
| Mean where both agree | 1,379 | 1.906 | 1.415 | 1.126 | 2.108 → 1.399 | 2.14 → 1.46 |

Against the agreeing observations, the mean absolute error also fell from 0.938 to 0.786 °C. RMS on the 113-day disjoint subset fell from 5.467 to 1.010. That subset still contains the same incident. Keep the check as a research tool. The trial diagnoses a potentially costly disagreement but cannot establish which measurement was correct or authorize an automatic change to forecast inputs.

Use Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier paired and continuity studies. From the model directory run `PYTHONPATH=python python -B tools/validation/bay_outage_continuity_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_outage_continuity_20261228/test_outage.py`. Both machines verified the results and passed 100 checks. The guest took 13 seconds and peaked at 105,750,528 bytes.
