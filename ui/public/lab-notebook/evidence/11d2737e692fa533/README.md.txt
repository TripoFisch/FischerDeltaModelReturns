# Could the missing terms or a forecast competitor already be in the archive?

Fourteen River Forecast Center points correspond to the [source panel](../budget216_sources_20261230/README.md). Neither frozen source has a qualifying original issue for any of the 98 point and date combinations. For the first six dates there are no matching forecast rows. For November 19 the first surviving provider stamps are November 24 at 18 UTC for six points and November 25 at 18 UTC for eight. Rows that describe earlier conditions and later forecasts cannot stand in for the missing issue. This tells us what survived in these snapshots. It does not describe agency coverage or skill.

The named bypass series have no matching rows in those seven target windows. An independent [archive](../river_operations/BYPASS.md) has response files for a November study. Its planned window overlaps 284 hours of the final start. The archived manifest and date overlap do not certify that every candidate series has complete, trustworthy measurements. A separate check is needed before assigning flow to any bypass.

## Check against official records

Reviewed December 30, 2026. Dates below identify the evidence, where supplied. None gives an accepted, contemporaneous intake or lateral rate for the seven starts.

- The [Yuba Water Agency](https://www.yubawater.org/205/Water-Sources) identifies the order of Englebright, Daguerre Point and Marysville. Its [South Canal maintenance description, pages 1 to 3](https://www.yubawater.org/DocumentCenter/View/7240/Exhibit-A-Statement-of-Work?bidId=#page=3) describes the intake about 1,500 feet upstream of Daguerre Point and return of some water through a fish bypass. A diversion can occur inside this reach. A design flow or annual entitlement cannot quantify daily net loss.
- A [1968 USGS study, page 16](https://pubs.usgs.gov/of/1968/0013/report.pdf#page=16) tabulates 1967 monthly flows between Merced Falls and Stevinson and describes possible seepage in dredge tailings near Snelling. That wider reach and those historical rates do not establish the 2026 exchange.
- The [April 2006 State Water Board station appendix](https://www.waterboards.ca.gov/waterrights/water_issues/programs/hearings/delta_salinity/docs/compliance/wro06_2006_041406.pdf#page=15) and [DWR Exhibit 18A](https://www.waterboards.ca.gov/waterrights/water_issues/programs/hearings/delta_salinity/exhibits/dwr/dwr18a.pdf#page=17) locate Orange Blossom Bridge near 37.7830 N, 120.7500 W. The [archived NOAA OBBC1 metadata](../../../regions/sf-bay-delta/flood_stages.toml) gives a different position nearby. The [Bureau of Reclamation map, Figure 3-7](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=54759#page=88) puts the Goodwin Dam diversion upstream of the bridge. Counting that withdrawal again between Orange Blossom and Ripon would be unsafe. An along-channel survey of both positions can test the release-proxy distance in the current geometry.
- [Bureau of Reclamation Appendix A, section A.6.2](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=55332#page=65) and its [November 17, 2026 facilities map](https://www.usbr.gov/mp/nodos/docs/2026-11-17-sites-reservoir-facilities-nod-exhibit-a1-eod-edits.pdf#page=1) identify possible withdrawals on the Sacramento. The Red Bluff pumping plant serves both the Corning and Tehama-Colusa canals. The [monthly follow-up](../budget216_river_withdrawals_20261230/protocol.md) checks the availability of actual diversions.
- The [USGS Yolo Bypass description](https://pubs.usgs.gov/sir/2005/5220/Introduction.html) and the earlier [operating study](../river_operations/BYPASS.md) distinguish measured channels from points where a gate can divert water. CDR minus RCS would not directly measure a particular gate. Signed flows, the intervening reach and the timing all matter.
- The configured [San Joaquin line](../../../regions/sf-bay-delta/san_joaquin.json) puts the Vernalis observation 1,495.1 m beyond its network end. That is the configured distance only. The gauge cannot be assumed to be the delivery point.

## Reproduction

Apply the [source setup](../budget216_sources_20261230/README.md), then run the checks in a fresh private output directory. The script inspects clock metadata and counts. It opens the existing archived manifest read-only. No live retrieval is needed.

~~~sh
C=$V/budget216_boundary_evidence_20261230
python -B -m pytest -p no:cacheprovider -q "$C/check_issues.py"
python -B "$C/agency_window.py" "$OP" "$REF" "$OUT/clock.json"
cmp "$C/clock.json" "$OUT/clock.json"
~~~
