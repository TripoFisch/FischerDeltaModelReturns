# Which sites have a matching water level?

Registered December 27, 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus earlier local repairs. This inventory tests coverage and leaves the measurements unchanged.

## November 19 noon through December 3 at 08 UTC

Of 1,328 possible quarter hours after issue the CDEC sensor snapshot contains the following paired measurements. Discharge units are m³/s and level units are metres. Neither slough had a local level or velocity series in this snapshot. Both upstream and downstream gauges had measured water levels.

| Station | Discharge | Level | Both |
| --- | ---: | ---: | ---: |
| Sutter | 1,323 | 0 | 0 |
| Steamboat | 1,327 | 0 | 0 |
| Freeport | 1,229 | 1,325 | 1,229 |
| Sacramento above Delta Cross Channel | 1,251 | 1,267 | 1,251 |

All four discharges and the last two levels were available simultaneously at 1,208 times spanning 331.75 hours. The original discharge values matched exactly, including gaps. All retained measurements had empty qualifiers. Revisions and historical delivery times remain unknown.

## December

The two standard water trial files include only discharge for SUT and SSS. The original water extracts have volume and flow, which cannot replace measured stage. The separate archive `amber30/sutter-ends.zip` has a level field in both numeric extracts. The plan history records the file name correction before opening the extract. Its clock, provenance and agreement need a [separate check](../bay_sutter_publication_20261227/README.md).

## Reproduction

From the model root in the project Python environment run `PYTHONPATH=python python -B tools/validation/bay_sutter_levels_20261227/verify.py`. Keep the original storm and gauge studies. For the December inventory run `inventory.py` with the original amber archives in the parent workspace. The saved listing includes only hashes, field names and station metadata. No legacy deployment script was run.

For the November extraction use `sensors.py /srv/fdmr-compute/salinity/nov19-frozen/gauges.sqlite` in a fresh bounded research folder. The database hash matched before and after. This took less than one reported second and 11,796,480 peak bytes. Both machines reproduced the support check. Guest verification with the pre-issue level collection for the next study and 91 regression tests took four seconds and 99,790,848 peak bytes.