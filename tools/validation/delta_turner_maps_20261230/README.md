# Turner Cut has two possible ways around an island

**Keep the existing hydraulics pending a two-mouth test.** In the seven open 2026 replays, Sturgeon's main tidal flow component arrived 81 to 99 minutes ahead of the Turner Cut discharge gauge. Nearby flow errors were smaller. The branch has about the expected wetted area. A side basin that fills at the local tide would change the current in almost exactly the wrong direction.

![Mapped banks, DWR terrain, channel 172 and the Turner Cut gauge positions](turner.png)

The gold trace joins inland node 142 to San Joaquin node 26 through reaches 174, 173 and 172. The river wraps both sides of the island near the junction. The inset shows why two nearby pins can assign the same gauge to different terrain. The peach patch is low land separated from the river. A low elevation alone cannot tell us whether it floods.

## Which parts of the map can we trust?

The graph sends channel 172 to node 26. Four other river reaches meet it there, channels 25, 26, 27 and 30. On the inland side, 173 and 174 form a chain to node 142, where 175 and 182 meet. The map trace represents a one-dimensional hydraulic reach. A line drawn across land does not imply the solver actually transports material through soil.

Two field sources place the station along 172. The [CDEC TRN listing](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TRN) and [USGS 11311300 listing](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-11311300?f=json) are 43 m apart. The USGS coordinate is on mapped water and 22 m off the axis. The CDEC coordinate lies outside mapped water and 65 m off the axis. Both sites project to the same part of the channel.

- The [geometry publisher](../../../python/fdmr_plugins/dsm2/grid.py) joins the drawn channel ends to hydraulic junctions. Channel 172 has end segments of 3 m and 392 m. Removing both gives 1,178.5 m, consistent with the solver length of 1,178.4 m. Using the entire 1,574 m drawing for distance interpolation places the 1,571-foot sediment position 246 m from the USGS point. Removing the joins reduces that gap to 94 m.
- Both listed positions project to 385–387 m along the inner path. The existing 1,270-foot position equals 387.1 m. The temperature and sediment checks use 1,571 feet, about 92 m farther along. The pins do not specify instrument depth or bank offset. The [earlier end-to-end check](../delta_mud_clock_20261230/README.md) bounds the timing effect of moving along this reach at under five minutes.
- A 5 m sampling interval along the last half of the display trace detects 440 m over one enclosed island on mapped water. Independent terrain screens at 0 and 0.5 m NAVD88 show 505 and 475 m. The island covers 17.7 to 19.8 ha. Each layer still has a connected water loop surrounding the island after shrinking every bank inward by one and then two 10 m grid cells. This exploratory result supports checking separate entrance pathways. It cannot tell us their sill heights, effective roughness, exchange or wetting schedule. See [mouth test](mouths.json).

## Is the problem shared by nearby stations?

Use the fixed 745-minute component of water level and discharge. Compare at identical 15-minute quarters in the seven periods. Subtract each series mean and project onto one complex sinusoid. Positive delay indicates the model is later. This is a timing diagnostic with finite, sometimes gapped records. Mean stage differences depend on vertical datums and are excluded from the timing comparison. These are historical replays.

| Station | Channel | Flow quarters | Median modeled / measured amplitude (m³/s) | Model flow timing | Model water-level timing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Turner Cut | 172 | 9,293 | 73.2 / 50.0 | 86 min early | 38–39 min late before November, 22–27 min early in November |
| Holland Cut | 117 | 9,378 | 463.6 / 410.5 | 15 min early | 22 min early |
| Old River at Highway 4 | 90 | 9,046 | 166.7 / 151.8 | 23 min early | 28 min early |
| Middle River | 144 | 9,355 | 176.9 / 305.7 | 27 min early | 22 min early |
| Old River at Bacon Island | 106 | 9,346 | 312.5 / 296.1 | 12 min early | 27 min early |
| Rough and Ready Island | 20 | 0 | Unavailable | Unavailable | 22 min early |
| Prisoners Point | 41 | 0 | Unavailable | Unavailable | Unavailable |

The 46,418 measured flow and 55,795 stage quarters are autocorrelated. Each column uses medians across periods, except where the Turner stage split is shown. Middle River's low amplitude deserves its own check. No immediate upstream and downstream pair of flow gauges brackets the two mouth pathways. The surrounding comparisons help localize the problem without uniquely identifying an individual branch.

### A separate observation clock question

Comparing **only measured levels**, Turner led Rough and Ready by about 64 minutes over the first five periods and by about five minutes in November. The corresponding model difference stayed around four minutes. Turner stage residual relative to Middle River moved from a median 61 minutes to near zero. The flow residual difference remained at about 60 minutes early in both groups. Turner velocity and reported discharge agree within 2.5 minutes in every replay. They may share a measurement system.

These differences warrant checking the original logger clock and the agency's timestamp conversion. They do not establish a wrong instrument, a daylight-saving error or a correction to apply. These replay windows do not cover the intervening clock change. The CDEC date labels agreed within each source row. No timestamps were shifted.

## Does missing storage have the right size and sign?

Start from the landward side, taking positive flow toward the San Joaquin. If incoming flow is unchanged, adding upstream area that rises and falls with the gauge contributes minus area times the stage derivative to outgoing flow. For complex stage amplitude Z, that unit-area contribution is −iωZ, with angular frequency ω = 2π / 44,700 s. Compare it with measured minus simulated flow. A direct extra storage hypothesis needs an angle near zero as well as sufficient area.

The discrepancy has median magnitude 46.4 m³/s. Its implied volume amplitude is 0.281–0.402 million m³ versus 0.056–0.067 million m³ in channel 172 and 0.191–0.217 million m³ in all three reaches together. The area scale from local stage would be 0.91–1.15 km². The angles differ by **157–179°** against the measured stage, 162–174° against modeled stage, and 149–159° against measured Rough and Ready stage. Adding synchronous storage is physically inconsistent with that residual under the fixed incoming-flow assumption. Reducing existing local storage alone would also be too small. Delayed exchange through a distant basin, splitting the tide across the island, or a different discharge arriving from upstream still merit testing.

The solver's mean surface area over channels 172–174 ranges from 0.603 to 0.624 km² by period. The four-neighbor connected map area assigned to those reaches is 0.609 km². At the two terrain cuts, using the USGS point or the nearest pixel supported by both the open-water map and terrain gives 0.534 and 0.580 km². These estimates were stable at both 300 m and 600 m search radii. Each 10 m pixel belongs to only one nearest rasterized axis. Changing the seed to the CDEC site without also requiring mapped water makes the apparent terrain area rise to 1.87–1.88 km² at 600 m while reaching none of main-stem channel 25. That identifies disconnected low land. The terrain areas are plan-view screens, not active hydraulic volume.

We checked all three 5-minute step fluxes within each quarter against changing channel volume. For channel 172 the largest period RMS discrepancy is below 0.027 m³ per quarter. The small nonzero summed flow around node 26 is also retained in the output. It is a local diagnostic with rounded states and possible external fluxes.

**Next field test.** Confirm whether both water paths carry flow, their channel sections and the water levels on each side of the island. Then test a conservative fork with separate paths and a shared storage inventory against the same stations. Retain the single reach as the control. Verify station clocks before using stage differences for calibration.

## Reproduction and sources

Use the pinned water inputs from [the clock study](../delta_mud_clock_20261230/README.md). Open starts are August 19, September 3 and 18, October 3 and 18 and November 2 and 19, 2026. The first six cover 14 days, the last 332 hours. Exact unflagged CDEC sensor 1, 20 and 21 readings use fixed UTC minus eight hours, with missing sentinel values removed before unit conversion. We require 75 percent simultaneous support. Observations never enter a hydraulic replay here. Do not make forecast-skill claims from this comparison.

- [Acquisition receipts and model summaries](flow.json), [paired comparisons](contrasts.json), [survey and station data](map.json) and [island checks](mouths.json) preserve source hashes and outcomes.
- The historic geometry extract provides regional channel lines and junctions from the [DWR grid release](https://data.cnra.ca.gov/dataset/ee79557d-1280-488b-9408-80e634119423/resource/fdcd15c6-693b-4feb-92e3-e4c481ae87f3). Direct re-download returned HTTP 403. We used the already pinned archive, with the publisher's rounded vertices and added joins. We do not claim a fresh raw-line survey.
- [DWR Bay–Delta 10 m DEM, March 2025](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d) uses NAD83 UTM zone 10N and metre elevations relative to NAVD88. Mapped water is from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Protomaps](https://protomaps.com/). Fixed elevations cannot identify levee operation, private structures or actual tide height.

Use a clean scratch directory OUT, the local directory INPUT with the pinned extract.zip and dem.zip, the trusted replay collection W, and the September 18 cache SEPT. Recover or check the public vintage in a separate worker without access to solver caches. Exact historical bytes may be unavailable if the public service revises data. Use only locally generated trusted water caches. Never load external pickle files.

```sh
python restore.py "$OUT"
# Offline commands in this directory
python check_turner.py
for day in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python water.py "$W" "$SEPT" "$OUT" "$day"
done
python components.py "$OUT" "$OUT/flow.json"
python contrasts.py "$OUT" "$OUT/contrasts.json"
python terrain.py "$INPUT" "$OUT" "$OUT/map.json"
python mouths.py "$INPUT" "$OUT" "$OUT/mouths.json"
python atlas.py "$INPUT" "$OUT" "$OUT/turner.png"
for result in flow contrasts map mouths
do
    cmp "$result.json" "$OUT/$result.json"
done
```
