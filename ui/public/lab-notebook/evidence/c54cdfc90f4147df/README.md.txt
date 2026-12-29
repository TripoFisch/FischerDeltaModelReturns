# Reversals, gate openings and missing operations

## Where the evidence stops

The [Bay setup](../../../regions/sf-bay-delta/dsm2.toml) fixes the five Clifton Court gates at 7.02 ft. The older schedule had emptied the forebay when paired with another year’s pumping. This is an important distinction between controlling a structure and prescribing a daily pump series. An hourly record of downstream pumping still leaves the timing and head at each intake gate unknown.

The pilot used USGS 11313240, the [CDEC Banks catalogue](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HRO), the records at Clifton Court and the north and south approaches. The [DWR South Delta report](https://www.water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/South-Delta-Temporary-Barriers-Project/Reports/Evaluation-of-Salinity-Patterns-and-Effects-of-Tidal-Flows-and-Temporary-Barriers-in-South-Delta-Cha.pdf#page=171) identifies the approach gauges. Their daily balance could not establish the direction at the intake. The WDL trace index request returned HTTP 403. The comparison retained this gap.

At [Herring River](https://waterdata.usgs.gov/nwis/uv?site_no=011058798) in Massachusetts the two measured heads and signed discharge overlapped for 344 quarter hours. The [USGS report](https://pubs.usgs.gov/sir/2020/5120/sir20205120.pdf#page=18) describes the limitations of the meter around slack water. The experiment used the [opening dimensions](https://herringriver.org/wp-content/uploads/2023/03/SKM_C224e17031409060.pdf#page=6) and [invert estimate](https://herringriver.org/Files/HerringRiverFULLFinalReport.pdf#page=123) as fixed assumptions.

| Wellfleet control | Mean absolute error in ft³/s | RMS error in ft³/s | Absolute net volume error in ft³ | Turns within 15 minutes |
| --- | ---: | ---: | ---: | ---: |
| Single sluice | 83.967 | 94.961 | 246,817 | 14/14 |
| Three symmetric openings | 268.701 | 330.767 | 56,264,942 | 14/14 |
| Sluice with ebb flaps | 86.003 | 103.189 | 26,183,881 | 14/14 |
| Flaps with gap | 83.185 | 101.054 | 25,302,750 | 14/14 |
| Half-step response | 84.517 | 95.873 | 26,097,843 | 7/14 |

These are calculations using contemporaneous measurements. A small net error can hide large opposing errors. Positive is ebb in this comparison.

## Reproduction and material available

Start with the [December 29 study base](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/ff65dbf725efdc0de619ea33758be256a3dae82b), Python 3.13.5 and the matching Sturgeon 2.1.3 Python extension. Work in empty scratch. Read the frozen plan linked in each experiment first. The public acquisition programs can retrieve revised data. Run `python acquire.py` and `python herring.py --parse` to rebuild the Massachusetts comparison. Use `metadata.py`, `catalog.py` and `segments.py` for the California sources and the 2023 windows. For the 2026 collection use `recent_data.py`. Those requests cover edge days as well. Do not equate returned rows with good readings.

The tables here summarize the original run. The individual numerical files could be verified by digest on the guest but could not be copied into this notebook. The 2023 analysis script on the working machine had already been generalized for 2026 and did not match the version run. We omitted that untested version. For the 2023 calculation follow the registered [coverage and sign rules](balance-plan.md) and [pump comparison](banks-plan.md). Take the daily mean only when all 96 readings from each branch are present. Compare to the agency inflow using each time convention. The exact numerical program for this part is missing from this record. Both 2026 tests stopped at input collection.

The following SHA-256 digests identify the original input and result files. Retrieval timestamps can change the hashes of the receipt files.

```text
2ad272ba172212c102c43bf2055f00ad5f7f241d4012024f54eeaee0c0ca51b0  00065.json
e12c57df7c08041ba05eadb2bbb7aa28a4ca5fc79f67e14b445b4e0b4c2cf3b7  00060.json
e0ca98779f28a0dd60d867cae2898333d2a59c3cbc1decbbd9e6549ebffde976  branches.py
9a51dd0313203b45125b1a675b6d0ee1753dee3a5a26b1b385d2eab5c3dcc221  balances.json
60c9ef9aba4eccee47fae195c5dafaf89e436aa9f992c253b1d1db4589422bb4  catalog.json
d27c4862812cbb54b46478f410f55f528d43188011b3013cf93e56eb9d1036da  feeds.json
5c558c9b1887dbd4beabc64669da44b9f3e8efaac82b4cc30d0d937dfc9370d7  inputs.json
79afcb2ad2f2bd7482cf35aebbc7a364b2ba2aef9751aa322503eab446a12cb1  inventory.json
80eb0e38790d8677a36b280a266a47de3a92f15443889588d4817db22dd62a0d  pumps.json
c62c9a29cb67c00ee5908f170981e951fd6a4e9e35645881c5c179360984320b  recent.json
7a2e8e1008107ca062e6857b21821e0d4e397a17c633abfff7aeb0e06e6b4c4f  scores.json
a8dd5226ae4eea36c9a3fded4c4f645c94c8ed0b596b72ac0382d83cd96cb917  support.json
815650111eda240a286da3da9b3e4102c33c042ab4b0063b016e809396eb08a3  west.json
adacd66a85a65ded35952832f95d3acce00dd4b4ba4602123d19d4d20ac0b29e  matched.csv
```
