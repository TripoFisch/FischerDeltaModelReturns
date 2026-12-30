# Sediment samples and the gauges used to judge the Delta

Recorded 30 December 2026 UTC. The public search found **zero direct suspended sediment concentration (SSC) observations** for the November replays. No score for a solver, an issued forecast, a competing model or a last-reading forecast can be calculated from an empty overlap. Historical grabs answer two different questions. How different are the measurements across depths, and how well does an optical conversion agree with water that went to the lab?

## Evidence and coverage

- [USGS discrete samples](https://api.waterdata.usgs.gov/samples-data/) were queried for parameter 80154 and again by the SSC characteristic. The [Water Quality Portal](https://www.waterqualitydata.us/) WQX3 query covered the combined interval including the intervening gap. Both also returned nonempty earlier controls. These portals can share data. [California CEDEN](https://publish.data.ca.gov/dataset/surface-water-chemistry-results) and its [augmented chemistry release](https://publish.data.ca.gov/dataset/surface-water-chemistry-results-ceden-augmentation) were screened by analyte and last sample date statewide. Their suspended solids records do not establish SSC.
- The [measurement table](samples.csv) contains 416 USGS result identifiers, concentrations in mg/L and depths in feet. It retains accepted laboratory results from 949 records at eight stations. [Screening counts](screening.json) show omissions. Counts by site and instrument use different support. Multiple samples per depth per day are removed from the primary table. [Sensitivity checks](quality.json) use original visits to examine repeat samples. Every retained site has a 1 mg/L reporting limit. No retained row includes a precision or confidence interval. A reporting limit is not an uncertainty band.
- The optical columns show [USGS 63680](https://api.waterdata.usgs.gov/docs/ogcapi/) FNU and [California DWR CDEC](https://cdec.water.ca.gov/) FNU or NTU by site, each matched separately. No value is substituted for a missing sensor. Of 189 USGS pairs, 64 on complete two-level Benicia days enter calibration. Of 184 CDEC matches, 91 earlier days enter local calibration and 93 later days test it. These are tests of proxy conversion. The stations supply reference points in [the Delta configuration](../../../regions/sf-bay-delta/dsm2.toml). The gauges can report different parts of a cross-section. Rio Vista's 720 m separation is the largest.
- [Search and collection rules](plan.md), [depth and site transfer](transfer.md), [local tests](sites.md) and [sensitivity](quality.md) give the sequence of experiments. The historical samples predate both replay windows. The source receipts contain no salt, temperature or forecast streams.

## Offline reproduction

Run from this folder with Python 3.11 or later and NumPy. The frozen site configuration is under the project root. The score program reads the original site slopes and intercepts there. They are also echoed in [the result](score.json).

```sh
python check_field.py
python score.py /tmp/sediment-score.json
```

Compare with [score.json](score.json), allowing tiny floating-point variation from least squares. All shifts mean converted concentration minus the measured concentration. Negative changes in error are improvements. A close result at one station does not demonstrate that a correction travels, and intervals here represent variation between sampled days.

To reproduce collection screening and the unusual field visit, use a directory holding the public responses listed in [the source manifest](sources.json). It records exact URLs, filenames, retrieval times and checksums. No automatic network access takes place. The full replies stay on the research guest. Agency corrections or response ordering can change bytes and stop a recheck. A new data vintage needs a new receipt, with any newly available samples reviewed individually before scoring.

```sh
python field.py "$ARCHIVE" "$EMPTY_OUTPUT_DIRECTORY"
python quality.py "$ARCHIVE" "$EMPTY_OUTPUT_DIRECTORY/quality.json"
```

Compare the regenerated samples and screening with this folder before running the sensitivity test. It reads the retained sample table alongside the original raw visits. One diagnostic used the [USGS sediment laboratory description](https://www.usgs.gov/centers/new-mexico-water-science-center/new-mexico-water-science-center-sediment-laboratory) to identify an evaporation-method caveat. We preserved the published result. No operational correction or flag follows from this audit.
