# Seasonal river check

Use the [CNRFC hourly forecast archive](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php). The provider publishes hourly flow in thousands of cubic feet per second. The repository adapter converts this to cubic metres per second. Every input used is identified in receipt.json. Provider headers or contents may change later, so use the retained original files for an exact reproduction.

Place the repository python package, tools/validation and these studies under tools/validation on PYTHONPATH, adding the suffix _20261231 to each directory name.

- river_seasons
- river_pulse_volume
- river_wave_consensus
- river_offset
- river_guidance
- river_response
- river_memory
- salt_vintage
- salt_provenance

Use the matching private database from the December river comparison and the unmodified pairs file as a station list. Use a new scratch directory. For fresh acquisition, the optional first command waits at least five seconds between requests and stops on a server limit. Do not replace an original archive after grading.

```sh
q=tools/validation/river_seasons_20261231
python "$q/agency.py" "$downloads" 168
python -m pytest -q "$q/test_seasons.py"
python "$q/seasons.py" "$store/fdmr.sqlite" "$work/agency2/paired.jsonl" "$downloads" "$scratch"
python "$q/grade.py" "$scratch" "$store/fdmr.sqlite"
```

The initial reading is two to six hours old. Monthly means the observation time was early enough but the archive does not prove when it arrived. Received means the local database also has a pre-start retrieval time. A provider timestamp is still a proxy for publication. No issued Sturgeon score is inferred. Day one and later refer only to the shared window. A blank agency comparison means that its forecast did not span the requested times. Counts of stations below a one percent improvement are separate from the raw counts of wins.

The block projection preserves the sampled two-day interior but its first and last values are free. The daily projection fixes the start and end of each day. The restricted projection further restricts each interior change to the interval between the change control and the older trajectory relative to the initial flow. The unobserved stretch after CNRFC ends uses the last model estimate, never an extrapolated agency competitor.
