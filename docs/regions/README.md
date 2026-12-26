# Regional configuration and cycle times

Generated from the regional files by `python -I tools/docs_index.py`. All times use the clock shown. These are configured start times. The shared lock can delay a run.
An hourly exception is an hour number. Use the [runner guide](../../runner/README.md) to check installed timers and current publications.

| Region | Clock | Hourly | Full | Nightly |
| --- | --- | --- | --- | --- |
| `bosporus` | UTC | Each hour at :30 except 04 | — | 04:30 |
| `columbia` | UTC | Each hour at :36 except 09 | — | 09:36 |
| `humboldt-bay` | UTC | Each hour at :00 except 01 | — | 01:00 |
| `mississippi-atchafalaya` | UTC | Each hour at :06 except 03 | — | 03:06 |
| `ny-harbor` | UTC | Each hour at :12 except 05 | — | 05:12 |
| `puget-sound` | UTC | Each hour at :24 except 06 | — | 06:24 |
| `rhine-meuse` | UTC | Each hour at :48 except 23 | — | 23:48 |
| `sf-bay-delta` | UTC | Each hour at :18 except 00, 06, 08, 12, 18 | 00:18, 06:18, 12:18, 18:18 | 08:18 |
| `test-colorado` | UTC | Each hour at :54 except 07 | — | 07:54 |
| `venice-lagoon` | UTC | Each hour at :42 except 02 | — | 02:42 |

## bosporus

Istanbul, the Bosporus & Golden Horn (Two-Way Stratified Strait)

[Viewer](https://tripofisch.com/sturgeon/bosporus/?region=bosporus) · [Reaches, handoffs and sources](../../regions/bosporus/region.toml) · [Environment](../../regions/bosporus/environment.toml) · [All regional inputs](../../regions/bosporus)

- **1d-tidal-network** — `tidal`
- **river-routing** — `alibey_kagithane`

## columbia

Columbia River estuary, Bonneville Dam and Willamette Falls to the sea

[Viewer](https://tripofisch.com/sturgeon/columbia/?region=columbia) · [Reaches, handoffs and sources](../../regions/columbia/region.toml) · [Environment](../../regions/columbia/environment.toml) · [All regional inputs](../../regions/columbia)

- **1d-tidal-network** — `tidal`
- **river-routing** — `willamette`

## humboldt-bay

Eureka & Humboldt Bay (Arcata Bay, Woodley Island & South Bay)

[Viewer](https://tripofisch.com/sturgeon/humboldt-bay/?region=humboldt-bay) · [Reaches, handoffs and sources](../../regions/humboldt-bay/region.toml) · [Environment](../../regions/humboldt-bay/environment.toml) · [All regional inputs](../../regions/humboldt-bay)

- **1d-tidal-network** — `tidal`
- **river-routing** — `mad`

## mississippi-atchafalaya

Lower Mississippi-Atchafalaya Delta (Old River to the Gulf)

[Viewer](https://tripofisch.com/sturgeon/mississippi-atchafalaya/?region=mississippi-atchafalaya) · [Reaches, handoffs and sources](../../regions/mississippi-atchafalaya/region.toml) · [Environment](../../regions/mississippi-atchafalaya/environment.toml) · [All regional inputs](../../regions/mississippi-atchafalaya)

- **1d-tidal-network** — `tidal`
- **river-routing** — `mississippi_head`

## ny-harbor

New York-New Jersey Harbor, East & Harlem Rivers, Newark & Raritan Bays, and the tidal Hudson to Troy

[Viewer](https://tripofisch.com/sturgeon/ny-harbor/?region=ny-harbor) · [Reaches, handoffs and sources](../../regions/ny-harbor/region.toml) · [Environment](../../regions/ny-harbor/environment.toml) · [All regional inputs](../../regions/ny-harbor)

- **1d-tidal-network** — `tidal`
- **river-routing** — `passaic`

## puget-sound

Puget Sound, Elliott Bay & the Green-Duwamish River (Admiralty Inlet & Deception Pass to Olympia)

[Viewer](https://tripofisch.com/sturgeon/puget-sound/?region=puget-sound) · [Reaches, handoffs and sources](../../regions/puget-sound/region.toml) · [Environment](../../regions/puget-sound/environment.toml) · [All regional inputs](../../regions/puget-sound)

- **1d-tidal-network** — `tidal`
- **river-routing** — `green`

## rhine-meuse

Rhine-Meuse delta, Lobith and Eijsden to the North Sea

[Viewer](https://tripofisch.com/sturgeon/rhine-meuse/?region=rhine-meuse) · [Reaches, handoffs and sources](../../regions/rhine-meuse/region.toml) · [Environment](../../regions/rhine-meuse/environment.toml) · [All regional inputs](../../regions/rhine-meuse)

- **1d-tidal-network** — `tidal`
- **coastal-field** — `sea`
- **river-routing** — `waal`, `nederrijn`, `ijssel`, `bovenrijn`, `pannerdensch`, `maas`

## sf-bay-delta

San Francisco Bay-Delta, Shasta Dam to the Golden Gate

[Viewer](https://tripofisch.com/sturgeon/bay-delta/?region=sf-bay-delta) · [Reaches, handoffs and sources](../../regions/sf-bay-delta/region.toml) · [Environment](../../regions/sf-bay-delta/environment.toml) · [All regional inputs](../../regions/sf-bay-delta)

- **1d-tidal-network** — `delta`
- **2d-field** — `bay`
- **canal-network** — `canals`
- **coastal-field** — `coast`
- **river-routing** — `river`, `american`, `feather`, `yuba`, `bear`, `mokelumne`, `cosumnes`, `calaveras`, `san_joaquin`, `tuolumne`, `stanislaus`, `merced`, `cache`, `yolo`, `putah`

## test-colorado

Colorado River, Glen Canyon Dam to Grand Canyon

Test fixture · [Reaches, handoffs and sources](../../regions/test-colorado/region.toml) · [Environment](../../regions/test-colorado/environment.toml) · [All regional inputs](../../regions/test-colorado)

- **river-routing** — `river`

## venice-lagoon

Venice Lagoon (Laguna di Venezia) & the Four MOSE Storm Barriers

[Viewer](https://tripofisch.com/sturgeon/venice-lagoon/?region=venice-lagoon) · [Reaches, handoffs and sources](../../regions/venice-lagoon/region.toml) · [Environment](../../regions/venice-lagoon/environment.toml) · [All regional inputs](../../regions/venice-lagoon)

- **1d-tidal-network** — `tidal`
- **river-routing** — `dese`
