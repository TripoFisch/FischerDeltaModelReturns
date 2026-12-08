# The fish surveys' and anglers' history, and the fishing rules against it (#183)

The fishing forecast's rules (`regions/sf-bay-delta/fishing.toml`, applied by `fdmr_plugins.biology.fishing`) come from the literature and the regulations, and, since #190, some months and one range from the fish surveys (below). These tools bring in the history that can test them: the estuary's fish surveys, the anglers' survey, and fish tissue chemistry. They score the rules against it, and change none of them themselves.

## The data, and what may be published

The data are downloaded by hand into a folder outside the repository, one subfolder per source, each with its own `MANIFEST.md` (where it came from, when, its checksums and its terms). Nothing downloaded is run: R scripts and Access databases are left alone, and `.rda` files and spreadsheets are read as data.

| Source (folder) | What | Terms, and what goes into the repository |
| --- | --- | --- |
| `ltmrdata-github` (ref:ltmrdata) | IEP's ten fish surveys in common columns, 1959-2026: each sample's place, time, temperature and salinity, and its catch by taxon and length | CC BY 4.0 (edi.1075.1): aggregates go into `results.json` |
| `cdfw-bay-study` (ref:cdfw_baystudy) | The Bay Study's catch matrices, 1980-2025: every tow, with the midwater trawl's surface and column-average water and the otter trawl's bottom water, and catch by age class | CDFW's public library; on EDI under CC BY 4.0: aggregates may go in |
| `cdfw-cvas` (ref:cdfw_cvas) | The Central Valley Angler Survey, July 2009 to December 2016: monthly angler-hours and fish kept and released by river section | Its metadata asks users to contact the project's lead before use: **nothing made from it is committed** until the lead agrees |
| `swg21-foodwebs-baystudy` (ref:swg21_foodwebs) | Monthly regional Bay Study catch per tow, by gear and age group, 1980-2020 | No licence: internal checks only; **nothing committed** |
| `ceden-tissue` (ref:ceden_tissue) | Mercury and PCBs in the Bay's and the Delta's sport fish | No licence field: **nothing committed** |

`fish.SOURCES` holds these terms. `rules_check.py` writes everything to `rules_check_all.json` in the output folder, outside the repository, and only the publishable parts to `results.json` here; a withheld source is named in `results.json` as withheld. Once a source's owner agrees, `--publish <source>` lets its aggregates in.

## The importers

Each reads its source from `--data DIR` (or `FDMR_FISH_DATA`) and writes a tidy table to `--out DIR` (or `FDMR_FISH_OUT`; by default `~/.cache/fdmr/fish_history`). An output folder inside the repository is refused. The tidy table's columns are in `fish.py`: date, place (the source's station or section), area and reach (where it lies in the model: `areas.toml`), species, life stage, measure, value, units and source.

| Script | Reads | Writes | Rows (30 Nov 2026) |
| --- | --- | --- | --- |
| `cvas.py` | the 49 wide CSVs (thousands commas; `-`, `not open` and `*`-flagged cells are missing, never zero) | `cvas_monthly.csv.gz`: angler-hours, kept and released by month, section and species | 26,257, July 2009 to December 2016 |
| `ltmr.py` | the ten surveys' `.rda` files (pyreadr) | `ltmr_samples.csv.gz` (each sample's time in UTC, place, water) and `ltmr_catch.csv.gz` (the rules' species, by sample and size class) | 783,398 samples and 597,579 catch rows, 1959 to 2026 |
| `baystudy.py` | the two catch matrices (openpyxl); station positions from `ltmr.py`'s table | `baystudy_tows.csv.gz` (surface, column and bottom water) and `baystudy_catch.csv.gz` (by age class) | 46,842 tows (22,601 midwater, 24,241 otter) and 38,869 catch rows, 1980 to 2025 |
| `swg21.py` | `fish_BayStudy_monthly.csv` | `swg21_monthly.csv.gz`: catch per tow by month, region, gear and age group | 10,224, 1980 to 2020 |
| `ceden_tissue.py` | the 4.3 GB CSV, streamed from its zip | `ceden_tissue.csv.gz`: mercury and summed PCBs per composite, with the congeners summed | 699, 1986 to 2024 |

Places: each survey sample is put in a coarse area of the estuary by the boxes in `areas.toml` (South, Central and San Pablo Bays, Carquinez Strait, Suisun Bay and Marsh, the west, north and south Delta), and so in a model reach (the Bay reach is Suisun Bay to the Golden Gate; the Delta reach takes in Suisun Marsh); a point in no box goes on the nearest river reach's line within 2 km. CVAS's sections, the Bay Study's embayment codes and the synthesis group's regions are mapped there too. Boxes are coarse: they name the area, not the channel.

Time: LTMRdata stores each sample's time in UTC (its code reads the surveys' Pacific clock times), so it is kept as `time_utc`. The Bay Study's matrices give Pacific clock time, converted the same way; for the tows both hold, 99% agree to within half an hour.

Life stage: the Bay Study's own age classes where it gives them; otherwise by fork length against `fish.LIFE_STAGE_MM` (striped bass's legal minimum, ref:ccr14_575; white sturgeon's 40 inches; the others FDMR's reading, weak). It only splits the tables: nothing is scored by it.

## The check: `rules_check.py`

For each species of the rules:

1. **Presence by month**, from the surveys (salvage left out: it is the pumps' catch, not a place's): the share of samples in the rule's reaches that caught the species, all sizes and adult-size apart, against the rule's months, or, for a season given month by month (`monthly_catch_percent`, `monthly_season`), against each open month's factor relative to the largest (closed months left out: they are the regulations', not the fish's).
   Apart, **the export facilities' salvage** (LTMRdata's, 1993-2026): the months each species is met in the south Delta's water, all sizes, against a protected species' flagged months. Not a place's catch (fish are drawn to the pumps), but a daily record where few surveys sample.
2. **The anglers' catch by month** (CVAS): catch per angler-hour and each month's share of the catch, in the rule's reaches, against the season factor (`fdmr_plugins.biology.fishing.season_of`, tested to be the same). A month without effort is missing, not zero; the rule's closed months are left out.
3. **The water where each species is caught**: catch per sample in each of the rule's salinity and temperature bands, relative to the best band, against the band's score relative to the best, over all months and in the season's main months (a factor at least half the largest). The season's months judge a band: a forecast score is the season times the band, and over all months a band also takes in the season (warm water is summer's). For a protected species, the share of its catch inside the ranges it is flagged in.

Each is scored with the standard measures (the history as observed, the rule as modelled) and said in words where they disagree: a month outside the rule's months with at least half the peak's occurrence; a rule month with under a tenth of it (for a protected species: never met); a month's factor, or a band's score, more than 0.3 from the relative occurrence or catch. Fewer than 30 samples with the species: too few to judge. What the data cannot test is said: Chinook's runs are not told apart in these data, so the winter and spring runs' rules are not tested, and the surveys' Chinook, shad and striped bass are mostly juveniles, so for those only the adult-size presence and bands count.

Run 30 Nov 2026, before the changes below (`results.json` and docs/validation/sf-bay-delta.md now show the rules after them). From the surveys:

- **White sturgeon:** every month has them (no month below 0.40 of the peak), as the rule's year-round reaches assume. The salinity bands match where the surveys catch them, all sizes: relative catch 0.65, 1.00, 0.52, 0.20 and 0.06 in the five bands in the spawning months against the rule's 0.70, 1.00, 0.70, 0.40 and 0.20 (r 0.99, Willmott 0.95; out of them r 0.95). Adult-size fish are too few (24) to judge. 11% of the fish were caught outside 9-24 °C (5.0-25.9 °C).
- **Green sturgeon:** met in every month (0.40 to 1.00 of the peak), as the rule now flags. But 63% of the 126 fish the surveys caught (mostly juveniles and sub-adults) were in water fresher than the flagged range's 8.8 psu, and only 31% inside both flagged ranges, against 20% of all samples: the salinity range would miss most of the green sturgeon met in the Delta.
- **Striped bass:** adult-size fish are in the surveyed water mostly April to June (0.81 and 1.00 of the peak in May and June) and seldom August to October (0.09-0.10), as the rule's own text says (back to the bays and the ocean after spawning), though the rule's months are every month. In the spawning months adult-size fish were caught at a quarter the rate in fresh water that they were in brackish (0.23 against 1.00), against the rule's 1.0 fresh and 0.5 brackish: the surveys do not sample the upper river's spawning grounds, so this is weak evidence.
- **American shad:** adult-size fish peak in May and June and are still common in July and August (0.58 of the peak), outside the rule's months, and nearly absent in March and April (0.00-0.02), which the rule scores 0.3% and 18%. By temperature, adult-size catch was highest at 20-24 °C (1.00), then 16-20 °C (0.84), and low below 16 °C (0.08) and above 24 °C (0.57), against scores of 0.7, 1.0, 0.5 and 0.3 (r 0.54).
- **Fall-run Chinook:** adult-size fish in the surveys peak in October (September 0.54, November 0.42), as the rule's August to November; at 18.9-21 °C relative catch was 1.00 against a score of 0.5 (73 fish, weak).
- **Winter- and spring-run Chinook:** not tested (runs not told apart).

The anglers' comparison (CVAS) is in `rules_check_all.json` outside the repository, withheld under its terms.

Nothing was changed then: these were recorded, as the project's rule is, and the proposals went to the owner (#190).

## The rules changed from this check (#190, 1 Dec 2026)

The owner approved four changes on 30 Nov 2026, resting on the fish surveys alone (1 Dec 2026): the surveys through LTMRdata (CC BY 4.0). The anglers' survey is not used, and nothing made from it is in the rules. `fishing.toml` gives each number's source.

| Species | Before | After |
| --- | --- | --- |
| Green sturgeon (flagged) | flagged at 11.9-21.9 °C and 8.8-32.1 psu, the ranges tagged fish were tracked in | 11.9-21.9 °C and 0-32.1 psu: into the Delta's fresh water, where 63% of the 126 fish the surveys caught were |
| Striped bass | every month's season 1 | each month's adult-size occurrence relative to June's: 0.23, 0.22, 0.17, 0.40, 0.81, 1.00, 0.16, 0.10, 0.09, 0.09, 0.13, 0.28 (January to December) |
| American shad | the Clarksburg trap's share of the run (Stevens 1987): March 0.3%, April 18.2%, May 65.5%, June 15.9%, other months 0 | adult-size occurrence relative to June's: 0.04, 0, 0, 0.02, 0.71, 1.00, 0.58, 0.58, 0.19, 0.04, 0.07, 0.03 |
| Fall-run Chinook | August to November 1, other open months 0 | August 0.1, September 0.55, October 1, November 0.4, December 0.3 to the season's last day (16 December in 2026), from adult-size occurrence relative to October's |
| White sturgeon | unchanged: the bands match the surveys and the season stays the Report Card's | unchanged |

Scored by the same check (`rules_check.py --rules` on the old file, then on the new; n, RMSE, r and Willmott's d of the rule against the history):

| Comparison | Before | After |
| --- | --- | --- |
| Green sturgeon, share of its catch inside the flagged ranges (all sizes, 126 fish) | 0.31 (samples inside: 0.20) | 0.75 (samples inside: 0.68) |
| Striped bass, adult-size presence by month | 12, 0.75, -, 0.35 | 12, 0.003, 1.00, 1.00 |
| American shad, adult-size presence by month | 12, 0.35, 0.48, 0.67 | 12, 0.003, 1.00, 1.00 |
| American shad, temperature bands, adult-size, the season's months | May only: 4, 0.29, 0.71, 0.81 | May to August: 4, 0.08, 0.96, 0.98 |
| Fall-run Chinook, adult-size presence by month | 12, 0.35, 0.71, 0.77 | the 6 open months: 6, 0.02, 1.00, 1.00 |
| White sturgeon, salinity bands, all sizes, spawning months | 5, 0.14, 0.99, 0.95 | the same |

The months now agree because they are read from these records: for them the check shows the rule follows the record, not an independent test. What still disagrees, or is weak:

- **Green sturgeon at the pumps:** the export facilities met green sturgeon in every month, 128 counts from 1993 to 2026 (fewest in April and May, 0.34 and 0.26 of November's), in the south Delta, the Delta reach whose fresh water the flag now covers. The salvage records no salinity, so this says where they were, not in what water.
- **Green sturgeon:** 21% of its catch was colder than the flagged 11.9 °C (the temperature range is unchanged), and the flag now covers 68% of the surveyed places and times in the Delta and Bay, against 20% before: it says less about where they are more likely.
- **Striped bass:** the month-by-month pattern is mostly DJFMP's (1,683 of the 2,138 samples with an adult-size fish), at the Delta's and lower rivers' seine and trawl sites. The Bay Study, the one survey sampling the whole estuary every month, met adult-size fish all year (relative to its April: 0.57-0.68 December to March; 0.34, 0.38 and 0.22 August to October). The season factor is the same in all three reaches, so in the Bay it is lower in late summer and autumn than the Bay Study shows. A factor for each reach would follow both.
- **American shad, temperature:** over all months adult-size catch was highest at 20-24 °C, but that was the season (July and August are warm): within May to August it is highest at 16-20 °C (0.65, 1.00, 0.67 and 0.30 below 16, 16-20, 20-24 and above 24 °C, against scores of 0.5, 1.0, 0.7 and 0.3; 156 samples). The bands stay.
- **Fall-run Chinook, temperature:** in September and October adult-size catch at 18.9-21 °C was 0.89 of that below 18.9 °C, against a score of 0.5, and 0.41 above 21 °C against 0.1 (38 samples: weak).
- **White sturgeon:** adult-size presence by month disagrees with the Report Card's season (higher in May, June and October, lower December to March), from 71 samples over 67 years. The Report Card is the anglers' catch and the surveys catch few adults: no change (#190, item 5).

## Running it

With the downloaded data in `DATA` (Python 3.12 or later; pandas, pyreadr and openpyxl, `tools/requirements.txt`):

```
export FDMR_FISH_DATA=DATA FDMR_FISH_OUT=~/.cache/fdmr/fish_history
python -I tools/validation/fish_history/cvas.py
python -I tools/validation/fish_history/ltmr.py            # about 45 s, 3 GB of memory
python -I tools/validation/fish_history/baystudy.py        # after ltmr.py: its station positions
python -I tools/validation/fish_history/swg21.py
python -I tools/validation/fish_history/ceden_tissue.py    # about a minute: streams 4.3 GB
python -I tools/validation/fish_history/rules_check.py     # writes results.json here
python tools/validation_doc.py && python tools/review_data.py
```

The tests (`python/tests/test_fish_history.py`) use small made-up samples: no survey data is kept in the repository.
