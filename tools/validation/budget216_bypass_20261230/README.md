# Tracing the Verona surplus across independent boundaries

The two archives share six instruments. All 6,818 values on common measurement clocks agreed to within 1.2 × 10⁻¹³ m³/s. This rules out a consequential difference between those copies. Both can still contain the same error. The [prior operations archive](../river_operations/BYPASS.md) retrieved these data on December 4. Only its November flow responses and the November 19 open panel are used on their exact 284-hour intersection.

The sign below is observed flow out minus measured flow in. A positive value describes a surplus reaching the outlet. It can arise from an unmeasured input, falling reach storage or meter bias. The earlier operations study uses the opposite sign. All rows compare the same intervals within each clock.

| Reach and boundary | Quarter-hour, m³/s | Hourly, m³/s |
| --- | ---: | ---: |
| Feather above Boyd's Landing | 2.04 | 2.02 |
| Wilkins, Boyd's and Bear to Verona | 103.70 | 104.01 |
| Same with CDR, signed RCS and FWB | 86.99 | 87.36 |
| Gridley and Marysville replace Boyd's, with bypass | 89.03 | 89.38 |
| Verona and American to Freeport | −4.56 | −4.66 |
| Whole exterior through Freeport with bypass | 84.47 | 84.72 |

The quarter-hour mask spans 250.75 hours, the hourly mask 248 hours. No gap was filled. For the quarter-hour comparison, the expanded middle deficit in accounted inputs is 78.52 million m³. The mean residual remained between 56.26 and 117.72 m³/s with opposing 5% gauge stresses. The corresponding whole exterior range was 50.48 to 118.46 m³/s. Substituting the upstream Feather and Yuba increased the residual by only 2.04 m³/s. The agreement of the combined boundaries weakens an explanation involving only a faulty reading at Verona.

## Direct terms and exclusions

CDR contributed 18.97 m³/s, signed RCS removed 2.25 and Big Notch FWB reported zero on the common mask. Of 1,136 RCS rows, 116 were excluded by the original quality check. All 51 valid negative readings remained signed. The FWB uncertainty scenario replaces eligible small values with endpoints ranging from 0 to 500 cfs. The middle residual ranges from 86.99 to 101.14 m³/s. This is a sensitivity only. Fremont crest FRE had 1,137 unusable readings and no measured support. Neither zero crest flow nor gate discharge from gate position was assumed. These terms do not identify individual intake rates or net return along the channel.

The [previous physical inventory](../budget216_boundary_evidence_20261230/README.md) explains the site locations and documentation dates. This ledger uses measured concurrent boundaries, so in-transit and floodplain storage remain unknown. Its exterior check cancels the internal FSB and Verona discharges algebraically at every interval. The maximum numerical difference was under 2 × 10⁻¹³ m³/s.

## Reproduction

Use the [preceding setup](../budget216_stress_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
C=$V/budget216_boundary_evidence_20261230
export PYTHONPATH="$PWD/$C:$PYTHONPATH"
P=$V/budget216_bypass_20261230
export PYTHONPATH="$PWD/$P:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$P/check_overlap.py"
python -B "$P/overlap.py" "$REF" "$OUT/bypass.json"
cmp "$P/results.json" "$OUT/bypass.json"
~~~
