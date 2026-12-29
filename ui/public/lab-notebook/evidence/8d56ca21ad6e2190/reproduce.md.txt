# Can nearby gauges identify a shared salt error?

These tests predict what a conductivity meter might report. Conductivity in µS/cm is a salt indicator. A smaller root mean square error means readings were closer. Each regional summary gives equal weight to each eligible station and start. One period can contribute to several lead checks. A regression count is the number of failed comparisons, not a count of independent events.

## What can be rerun

Use a local copy of these public research folders from the repository. No solver, new gauge requests, private archives or website changes are needed. The study ran under an offline one-core limit with 2 GiB of memory. Use Python 3.11 or later with assertions enabled. The exact interpreter version and input and result hashes are in verification.json. Paths under inputs are relative to tools/validation. The previous studies must include

- bay_montezuma_20261229 with the regional and competitor moments and October station positions
- bay_reaches_20261229 with channel path ranks, aligned station positions, the earlier meter eligibility table, six issue receipts, 25-hour motion and station innovation tables
- scorecard_20261225 with the thirtieth and thirtyfirst inventories and matched.csv.gz ledgers, plus thirtyfirst/audit.py

The verification script re-creates the results in its own study folder. Run in a disposable copy to preserve the published record. The default archive directory is the parent of this study. Set BAY_STUDIES to the absolute path of an equivalent tools/validation tree if needed. Run from this study folder.

```sh
python -B verify.py
```

That command performs synthetic sign, offset and zero-travel checks, regenerates each application, verifies the December source ledgers and compares byte hashes to prior results in the study folder. Run the following commands for individual steps, in this order.

```sh
for name in neighbors persistence through
do
    python -B supply.py freeze "$name"
    python -B supply.py "$name"
done
python -B december.py
for name in excursion travel confirmation
do
    python -B transit.py "$name"
    python -B supply.py "$name"
done
python -B december.py motion
python -B direction.py
```

The first attempt to feed the motion cases to the December script requested the previous group by its name. It stopped before reading December observations. The corrected version checks the common channel list within each group. Rerunning the initial three December outputs reproduced all three files byte for byte.

## Reading the evidence

In each frozen file, paths are the two closest eligible August donors along the channel graph. Geometry and meter eligibility stay fixed in all six regional comparisons. The adjustments hold the signed model-minus-observation error to subtract. In the motion tests, span and gross are simulated distances in metres over the preceding 25 hours. Point is the sign-reversed measurement innovation, so positive means the prelaunch estimate was too salty. The two public name aliases are identified by channel and fractional distance, independent of any outcome.

The six regional starts in 2026 are August 19, September 3, October 3, October 18 and November 2 at 08 UTC, then November 19 at 12 UTC. Each uses up to 336 hours. The last is 332 hours. Every target calculation uses the two immediately preceding windows plus at least 24 hours of reporting delay, conservatively treating all windows as 336 hours. The first two starts have no correction. Neither recovered November records nor protected dates enter. Some prior boundary forcing is a reconstruction. Instrument time cannot establish that a provider had delivered the measurement at issue.

An error equal to a modeled value minus a measurement is denoted by e. For constant adjustment d, the corrected mean square error is the original mean of e squared, minus twice d times the mean error, plus d squared. This calculation uses identical support. No signed estimate can be recovered from an error magnitude alone. The six-date archives supply both quantities. Instantaneous concentrations cannot be checked in these moment-only files.

Each pairs file lists the case, lead, site, count and errors before and after the adjustment. The reference is the held reading for regional rows and the matched DSM2 value for QUAL rows. Exclusions remain visible. Each summary preserves every increase over 5% and the full set of decision checks. The primary test covers the six initialization holdouts outside the previous Discovery Bay five. Regional and QUAL samples may repeat the same adverse comparison. The sign criterion for a donor pair does not require synchronous readings within each prior window. Different portions of the tide can be sampled at the two locations.

The December development control is the promoted column in the earlier public ledger. The current work does not promote any method. It uses the same issue, location code, quantity and measured time for the adjusted control and both comparators. A location match requires the same station code and model channel. These fields do not establish a common sensor depth or identical sub-channel coordinates. The 22 matching conductivity codes receive only the frozen adjustment. Seven further EC records remain unchanged. Prisoners Point uses channel 42 in December and 41 in the earlier test. Two practical salinity records have separate tables. The short group has no supported site under the two-issue and 24-reading rule.

In the December tables, lead counts hours from nominal issue. Elapsed counts time from publication to nominal target. Rows gives each archived pair one vote. Unique shares one vote equally among forecasts of the same reading within each panel. The direction test instead keeps one eligible forecast for each station and actual reading time. The newest and oldest available forecasts serve as separate checks. Its lead flag is only the registered direction screen, never acceptance as a model change.

## What would identify the physical source?

The three active boundary settings can be read in the salinity section of regions/sf-bay-delta/dsm2.toml. Martinez uses hourly CDEC MRZ and a 25-hour continuation mean. Sacramento inflow uses USGS 11447650 and the San Joaquin uses CDEC VER at Vernalis for the daily conductivity input. Island return flows and salt already in the channels can also affect these stations. None of the reported offsets distinguishes those sources. A future physical test would track separate conservative tracers for each incoming source and initial inventory. Its fingerprint must be calculated before looking at target errors. The correction would be inferred only from available donor readings and applied at the implicated source, with mass and nonnegativity checks and an independent challenge. No such physical run or finding is claimed here.
