# How the saved Sutter water levels compare with the gauges

Two registered studies on December 27, 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with local watershed repairs. The saved publication has useful water levels on its own clock. Its discharge differs from the December development case.

## Which record is this?

The December 27 publication extract contains 1,056 quarter hours from December 15 under the root label and 512 from December 20 at 16 UTC under the Sturgeon label. The measured discharge in the trial matched the [station archive](../bay_fork_stage_20261227/README.md). No channel-mean flow in either series matched the corresponding trial to within 0.00001 m³/s. Sturgeon's absolute differences reached 34.64 and 57.49 m³/s at Sutter and Steamboat. For the other series they reached 33.37 and 52.95. Do not combine these levels with the earlier trial. The root label alone cannot establish DSM2 identity.

Both model series and the three measured quantities at both sites overlap for 449 quarter hours, from December 20 at 16 UTC to December 25 at 08 UTC. Compare the water-level cycles after removing each mean. A linear trend and two harmonics are fitted on the actual times. These short windows cannot separate nearby frequencies.

| On the common clock | Sutter | Steamboat |
| --- | ---: | ---: |
| Observed 12.4206-hour level amplitude | 17.46 cm | 19.36 cm |
| Sturgeon level amplitude relative to observed | 1.39 | 1.30 |
| Level peak early | 0.48 h | 0.24 h |
| Level RMS after removing means | 10.32 cm | 8.28 cm |
| Observed flow amplitude | 11.65 m³/s | 75.74 m³/s |
| Sturgeon flow amplitude relative to observed | 4.69 | 0.97 |
| Flow peak early | 1.91 h | 0.42 h |
| Sturgeon flow RMS | 52.42 m³/s | 23.50 m³/s |
| Root flow RMS | 52.42 m³/s | 23.52 m³/s |

The fitted Sutter flow amplitude per metre of local tide was 226 m²/s against about 67 measured. The corresponding values at Steamboat were 292 and 391. Both local stage tides exceed the 20 percent screen. The oscillating water-level difference between sites was smaller in Sturgeon, 3.39 cm amplitude against 5.02 measured. A single factor applied to all tides would miss these different responses.

Both saved outputs predicted upstream flow during 108 Sutter quarter hours. Measured velocity and discharge were positive each time. At Steamboat both outputs had 160 upstream samples, including 33 with both indicators positive. There were 136 measured upstream discharge samples. At Sutter the two channel ends differed by only 1.69 m³/s RMS. The upstream end alone had an error of 51.83 m³/s and the downstream end 53.01. Changing ends cannot remove the discrepancy. Velocity from discharge divided by average area is only a comparison with the index velocity measured at the station.

## Reproduction

Run `PYTHONPATH=python python -B tools/validation/bay_sutter_publication_20261227/verify.py` from the model root in the project environment. Use `recover.py WORKSPACE` in an empty directory for a new extract from the original local `amber30/sutter-ends.zip`. Only numeric fields on the two channels were used. Source and output digests, the station pairs, the water file and the reader definitions are recorded in the receipts. Both machines reproduced the results. Guest verification with 91 regression tests took four seconds and peaked at 100,810,752 bytes.