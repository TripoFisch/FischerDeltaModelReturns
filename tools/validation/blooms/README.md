# The bloom forecast's rules against the surveys (issue #28)

The bloom forecast (`regions/sf-bay-delta/blooms.toml`, applied by `fdmr_plugins.biology.blooms`) classes water as unlikely, possible or likely to favour *Microcystis* from its temperature and salinity. Its thresholds come from the literature, not from these data, so both checks here are out of sample. Each sample takes the forecast's class from its own measured temperature and salinity, and the classes are compared by what was found in them. Intervals are 95%, from 2000 bootstrap resamples of sampling days (samples taken on one day are not independent).

| Script | Data | Compares the classes by |
|---|---|---|
| `check_1076.py` | Kurobe et al. (2022), EDI edi.1076.1 (ref:kurobe2022): 424 samples, 2014–2019 | *Microcystis* cells (qPCR), colony biovolume (tow net) and total microcystin: the share detected, the median and the upper quartile |
| `check_539.py` | Bashevkin et al. (2023), EDI edi.539.4, `environment.csv` (ref:bashevkin2023): 7,523 samples, 2007–2021 | the surveys' visual *Microcystis* rating (1 absent to 5 very high): the share rated present, medium or more, high or more |

The data are not copied here. Download each package's table from EDI and check its MD5 against the package's metadata (EML), as `results.md` records. Then, from the repository's root, with numpy and pandas (`tools/requirements.txt`):

```sh
python -I tools/validation/blooms/check_1076.py DATA.csv regions/sf-bay-delta/blooms.toml
python -I tools/validation/blooms/check_539.py environment.csv regions/sf-bay-delta/blooms.toml
```

Each prints its tables to the console. The outcome, and what the classes do and do not separate, is in `results.md`.
