# Reproducing the 23 local studies

Start with Sturgeon v2.1.3 at d4fb95abab589f11f09d7b3989f2552fe0bf83df plus the previous research input tree. Consult [receipts.json](receipts.json) for hashes and versions. The exact six tested windows and caveats are in the [study overview](README.md). Each experiment has a dated plan in this directory. Rebuild in a disposable copy because the scripts write their reports beside their source. The protected evaluation reserve and production runner are not needed.

## Check the retained series

Follow the [preceding study](../bay_west_delta_20261228/reproduce.md) for the compiled native library, test extras and the matching Python environment. Use a fresh interpreter and its ROOT, VAL, WD, FR, FORK, SHAPE, TIDAL and PYTHONPATH settings. ROOT points to the repository. RESEARCH is a separate scratch directory.

```sh
export TR="$VAL/bay_tidal_reach_20261228"
export PYTHONPATH="$WD:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
cd "$TR"
python -B -m pytest -p no:cacheprovider -q test_tidal_reach.py
python -B drivers.py
python -B flow_summary.py
python -B gauge_support.py compare
python -B contrast.py
python -B tidal_scores.py initial axes corridor vcu
python -B tidal_scores.py lengths slough mainstem
python -B tidal_scores.py emmaton partition instant memory memorybulk instantbulk
python -B tidal_scores.py neutral group-partition group-memory group-instant bank-memory bank-instant
python -B tidal_scores.py fronts pairedtrend front
python -B tidal_scores.py stress low3 high3 low10 high10
python -B tidal_scores.py trendstress trendlow3 trendhigh3 trendlow10 trendhigh10
python -B tidal_scores.py safestart margin marginlow3 marginhigh3 marginlow10 marginhigh10
python -B tidal_scores.py durable days dayslow3 dayshigh3 dayslow10 dayshigh10
python -B field_check.py margin corridor front axes memory days bank-instant bank-memory joint
python -B review_tide.py
```

Every archived artifact other than the receipt itself has a separate receipt in the file manifest. To compare runs under different numerical libraries, compare arrays with tolerance. A new compressed archive may have different bytes even if its numerical values agree. Rerunning the scores after formatting reproduced the original JSON and tables exactly. All 12 study tests and the 696 project regression tests from the preceding study passed on the research guest.

## Outside regions

The Rotterdam cases use scorecard_20261225/eighteenth/evidence. Morgan City uses morgan_heat_20261227. The New York raw rebuild requires its original offline scorecard data with the second and more directories and the observation database. Set FDMR_EVIDENCE_ROOT to that frozen directory. The four precomputed current arrays here suffice for the subsequent speed alternatives. The individual transfer JSON files contain receipts for their own station records.

```sh
cd "$TR"
python -B current_transfer.py --windows oct dec
for script in gain prism_transfer current_drag morgan_transfer morgan_response morgan_front rotterdam_transfer rotterdam_flux rotterdam_front
do
    python -B "$script.py"
done
```


## Rebuild the physical trials

Use the two frozen packages in POOL and create private case directories with water.py as described in the preceding study. They need the original bridge.cache and their own input receipts. Only read the private caches made by this process. Copy the exact Delta geometry and DWR archive into RESEARCH/input as extract.zip and dem.zip. Public files have their own SHA-256 receipts.

For the four USGS discharge sites and the two date ranges, use the [USGS continuous collection](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous) with monitoring_location_id=USGS- followed by the identifier, parameter_code=00060, f=json, limit=10000 and datetime set to the UTC range. Site 11337080 used a limit of 7000. The ranges are August 19 08 UTC through October 11 00 UTC and that instant through December 3 08 UTC, 2026. Store each response in RESEARCH/input under the name in public-flow.json. Use these same sites for past-ID.json from August 17 08 UTC through August 19 08 UTC with limit=1000. The station comparison uses 00095 in the time-series-metadata collection with limit=100 and the monitoring location for all four sites. Also query both long ranges with 00095 for the three sites with metadata. See agency-comparison.json for the names. Updates to provisional data and to server timestamps can affect hashes. The retained numerical histories, masks and episode outputs are the reference.

```sh
export ROOT RESEARCH
cd "$TR"
python -B flow_truth.py
python -B -c 'import group_limiter,os; group_limiter.prepare(os.environ["ROOT"]+"/python",os.environ["RESEARCH"]+"/build/tidalgroup")'
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    pkg="$POOL/frozen-20261204"
    if [ "$c" = nov19 ]; then pkg="$POOL/nov19-frozen"; fi
    cd "$RESEARCH/hypothesis/$c"
    python -B "$TR/probe.py" "$c"
    python -B "$TR/history_tide.py" "$pkg" "$c"
    python -B "$TR/delta_drag.py" "$c"
    for arm in axes slough mainstem
    do
        python -B "$TR/axis_water.py" "$pkg" "$c" "$arm"
    done
    python -B "$TR/branch.py" "$c" corridor vcu partition memory instant pairedtrend front low3 high3 low10 high10
    python -B "$TR/stress_front.py" "$c"
    python -B "$TR/guard.py" "$c" nominal low3 high3 low10 high10
    (
        export PYTHONPATH="$RESEARCH/build/tidalgroup:$PYTHONPATH"
        python -B "$TR/branch.py" "$c" group-partition group-memory group-instant
        python -B "$TR/paired_tide.py" "$c"
    )
done
cd "$TR"
python -B gauge_support.py survey
python -B agency_check.py
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    cd "$RESEARCH/hypothesis/$c"
    python -B "$TR/gauge_support.py" "$c"
done
```

Repeat the retained-series scoring block after the numerical rebuild. The grouped limiter is a separate temporary package. It changes only the sibling-port test, never the installed transport library.

