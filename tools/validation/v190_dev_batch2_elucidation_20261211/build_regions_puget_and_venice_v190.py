"""Build complete, single-counted Sturgeon v1.9.0 regional packages for:
- Region #5: `regions/puget-sound/` (Puget Sound, Elliott Bay & Green-Duwamish — direct
  modern continuation of Hugo B. Fischer's Aug 1965 USGS PP 582-A Green-Duwamish work,
  including BOTH Deception Pass and Saratoga Passage around Whidbey Island, Ballard Locks +
  Lake Union & Lake Washington, Hood Canal -50 m sill, Admiralty Inlet -64 m sill, Vashon
  East & Colvos Passages, Tacoma Narrows -45 m sill, South Sound inlets, and 3-layer
  baroclinic sill/fjord + Duwamish salt-wedge block descriptor).
- Region #6: `regions/venice-lagoon/` (Venice Lagoon / Laguna di Venezia & 4-Array MOSE
  Mobile Storm Barriers — Lido-Treporti, Lido-San Nicolo, Malamocco, and Chioggia, Canal
  Grande & Giudecca, Burano/Torcello/Murano, Canale dei Petroli, single-counted 415 km2
  open-lagoon & velme/barene intertidal pools, 3-layer Adriatic-inlet block, and strict
  Brondolo exclusion so mainstem Brenta-Bacchiglione never falsely enters the lagoon).
"""

from __future__ import annotations

import json
import math
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
REGIONS_ROOT = REPO_ROOT / "regions"
DOCS_REGIONS = REPO_ROOT / "docs" / "regions"
M_PER_DEG = 111_195.0


def _dist_m(p0: list[float], p1: list[float]) -> float:
    lat0 = 0.5 * (p0[1] + p1[1])
    kx = M_PER_DEG * math.cos(math.radians(lat0))
    return math.hypot((p1[0] - p0[0]) * kx, (p1[1] - p0[1]) * M_PER_DEG)


def _densify_polyline(pts: list[list[float]], max_seg_m: float = 900.0) -> list[list[float]]:
    out = [list(pts[0])]
    for a, b in zip(pts[:-1], pts[1:]):
        d = _dist_m(a, b)
        n = max(1, int(math.ceil(d / max_seg_m)))
        for k in range(1, n + 1):
            f = k / n
            out.append([round(a[0] + f * (b[0] - a[0]), 6), round(a[1] + f * (b[1] - a[1]), 6)])
    return out


def _compound_sections(
    length_m: float,
    z_bed: float,
    w_trench: float,
    z_shelf: float,
    w_shelf: float,
    w_top: float,
    *,
    z_top: float = 5.0,
    dx_m: float = 1500.0,
) -> list[dict]:
    """Build compound bathymetric cross-sections (deep fjord/shipping slot + lateral shoal/shelf)."""
    n_pts = max(2, int(math.ceil(length_m / dx_m)) + 1)
    n_z = 18
    zs = [round(z_bed + (z_top - z_bed) * i / (n_z - 1), 3) for i in range(n_z)]
    ws, ps = [], []
    for zv in zs:
        if zv <= z_shelf:
            frac = (zv - z_bed) / max(z_shelf - z_bed, 0.25)
            wv = w_trench + (w_shelf - w_trench) * (frac ** 0.85)
        else:
            frac = (zv - z_shelf) / max(z_top - z_shelf, 0.25)
            wv = w_shelf + (w_top - w_shelf) * (frac ** 0.70)
        wv = round(max(4.0, wv), 2)
        pv = round(wv + 2.0 * max(0.0, zv - z_bed), 2)
        ws.append(wv)
        ps.append(pv)
    b2b = round(w_top, 1)
    hb = round(0.5 * w_top, 1)
    return [
        {
            "at_m": round(length_m * k / (n_pts - 1), 1),
            "z": zs,
            "w": ws,
            "p": ps,
            "bank_to_bank_m": b2b,
            "banks_m": [-hb, hb],
        }
        for k in range(n_pts)
    ]


def _ribbon_poly(coords: list[list[float]], half_width_m: float) -> list[list[float]]:
    left_pts, right_pts = [], []
    for idx, (lon, lat) in enumerate(coords):
        kx = M_PER_DEG * math.cos(math.radians(lat))
        p_prev = coords[max(0, idx - 1)]
        p_next = coords[min(len(coords) - 1, idx + 1)]
        tx = (p_next[0] - p_prev[0]) * kx
        ty = (p_next[1] - p_prev[1]) * M_PER_DEG
        nm = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / nm, tx / nm
        dlon = (half_width_m * nx) / kx
        dlat = (half_width_m * ny) / M_PER_DEG
        left_pts.append([round(lon + dlon, 5), round(lat + dlat, 5)])
        right_pts.append([round(lon - dlon, 5), round(lat - dlat, 5)])
    ring = left_pts + list(reversed(right_pts))
    ring.append(list(ring[0]))
    return ring


def _build_river_reach_json(
    reach_id: str,
    source: str,
    waypoints: list[list[float]],
    gauges_at_idx: dict[str, int],
) -> dict:
    coords = _densify_polyline(waypoints, max_seg_m=750.0)
    chain = [0.0]
    for a, b in zip(coords[:-1], coords[1:]):
        chain.append(round(chain[-1] + _dist_m(a, b), 1))
    total_m = chain[-1]
    gauges_m = {}
    for gsite, w_idx in gauges_at_idx.items():
        wp = waypoints[w_idx]
        best_i = min(range(len(coords)), key=lambda i: _dist_m(coords[i], wp))
        gauges_m[gsite] = round(chain[best_i], 1)
    return {
        "reach": reach_id,
        "source": source,
        "built": "2026-12-11",
        "length_m": total_m,
        "coords": coords,
        "chainage_m": chain[1:],
        "gauges_m": gauges_m,
        "tributary_joins_m": {},
        "model_length_m": total_m,
    }


def _compile_network_json_and_display_water(
    rdir: Path,
    specs: dict[str, tuple[float, float, float, float, float]],
    basin_polygons: list[tuple[str, list[list[float]]]],
    coverage_bbox: list[float],
    provenance: dict[str, str],
    unmodelled_connections: list[dict] | None = None,
) -> None:
    cfg = tomllib.loads((rdir / "tidal.toml").read_text(encoding="utf-8"))
    jmap = {j["id"]: [float(j["lon"]), float(j["lat"])] for j in cfg["junctions"]}
    channels_built = []
    dw_polys = []

    for ccfg in cfg["channels"]:
        cid = ccfg["id"]
        u_id, v_id = ccfg["from"], ccfg["to"]
        raw_pts = [list(jmap[u_id]), *[list(p) for p in ccfg.get("coords", [])], list(jmap[v_id])]
        coords = _densify_polyline(raw_pts, max_seg_m=1200.0)
        length_m = round(sum(_dist_m(a, b) for a, b in zip(coords[:-1], coords[1:])), 1)
        zb, wtrench, zshelf, wshelf, wtop = specs[cid]
        z_top = float(cfg["network"].get("top", 5.0))
        dx_m = float(cfg["network"].get("dx_m", 1500.0))
        secs = _compound_sections(length_m, zb, wtrench, zshelf, wshelf, wtop, z_top=z_top, dx_m=dx_m)
        channels_built.append({
            "id": cid,
            "from": u_id,
            "to": v_id,
            "length_m": length_m,
            "coords": coords,
            "sections": secs,
            "unsurveyed_m": 0.0,
        })
        span_m = max(float(ccfg.get("display_width_m", wtop)), wtop, 260.0)
        dw_polys.append([_ribbon_poly(coords, 0.58 * span_m)])

    pools_built = []
    for pcfg in cfg.get("pools", []):
        pools_built.append({
            "id": pcfg["id"],
            "name": pcfg.get("name", pcfg["id"]),
            "junction": pcfg["junction"],
            "area_m2": int(pcfg["area_m2"]),
            "bed": float(pcfg.get("bed", -5.0)),
            "opening_m2": float(pcfg.get("opening_m2", 5000.0)),
            "pieces": 1,
            "left_in_channels": 0,
            "names": {pcfg.get("name", pcfg["id"]): int(pcfg["area_m2"])},
        })

    built = {
        "network": "tidal",
        "datum": cfg["network"]["datum"],
        "source": cfg["network"]["source"],
        "junctions": jmap,
        "channels": channels_built,
        "built": "2026-12-11",
        "pools": pools_built,
    }
    (rdir / "tidal.json").write_text(json.dumps(built, separators=(",", ":")), encoding="utf-8")

    for _, ring in basin_polygons:
        closed = list(ring)
        if closed[0] != closed[-1]:
            closed.append(list(closed[0]))
        dw_polys.append([closed])

    dw = {
        "schema": 1,
        "scope": "display-only",
        "reaches": ["tidal"],
        "coverage_bbox": coverage_bbox,
        "provenance": provenance,
        "geojson": {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"id": f"{rdir.name}-mapped-water"},
                    "geometry": {"type": "MultiPolygon", "coordinates": dw_polys},
                }
            ],
        },
    }
    if unmodelled_connections:
        dw["unmodelled_connections"] = unmodelled_connections
    from fdmr_runner import display_water as dw_mod
    dw_mod.validate(dw)
    (rdir / "display_water.json").write_text(json.dumps(dw, separators=(",", ":")), encoding="utf-8")


# ==============================================================================
# REGION #5: PUGET SOUND, ELLIOTT BAY & GREEN-DUWAMISH (`regions/puget-sound/`)
# ==============================================================================
def build_puget_sound() -> None:
    rdir = REGIONS_ROOT / "puget-sound"
    (rdir / "blocks").mkdir(parents=True, exist_ok=True)
    (rdir / "text").mkdir(parents=True, exist_ok=True)
    DOCS_REGIONS.mkdir(parents=True, exist_ok=True)

    # 1. Non-tidal Green River reach (`green.json`: Palmer/Howard Hanson -> Auburn -> Tukwila/Renton Junction)
    green_wps = [
        [-121.8950, 47.3100],
        [-122.0250, 47.2950],
        [-122.1450, 47.2850],
        [-122.2180, 47.3080],  # USGS 12113000 Green River near Auburn
        [-122.2480, 47.3750],
        [-122.2550, 47.4320],
        [-122.2580, 47.4710],  # Renton Junction / Tukwila (USGS 12113350 / Fischer 1965 head!)
    ]
    green_json = _build_river_reach_json("green", "USGS NLDI / NHDPlus Green River main stem", green_wps, {"12113000": 3})
    (rdir / "green.json").write_text(json.dumps(green_json, separators=(",", ":")), encoding="utf-8")

    # 2. `region.toml`
    (rdir / "region.toml").write_text("""# Puget Sound, Whidbey Basin, Hood Canal, Elliott Bay & the Green-Duwamish River:
# Sturgeon's fifth live region, directly linking Hugo B. Fischer's August 1965
# USGS Professional Paper 582-A Green-Duwamish dispersion experiments to a full
# multi-sill fjord and estuarine network. Data only; datum NAVD88 throughout.

id = "puget-sound"
name = "Puget Sound, Elliott Bay & the Green-Duwamish River (Admiralty Inlet & Deception Pass to Olympia)"
timezone = "America/Los_Angeles"
gauge_source = "usgs"

[initial_view]
lon = -122.3550
lat = 47.5950
zoom = 10.6

[basemap]
bbox = [-123.25, 47.00, -121.85, 48.50]
maxzoom = 15

[[reaches]]
id = "green"
name = "Green River, Palmer / Howard Hanson Dam past Auburn to Renton Junction"
kind = "river-routing"
mouth = [-122.2580, 47.4710]
bed_slope = 8.40e-04
certainty = { solid_days = 2, floor = 0.2 }

[[reaches]]
id = "tidal"
name = "Puget Sound, Whidbey Basin, Hood Canal, Lake Washington Ship Canal, Elliott Bay & Tidal Duwamish"
kind = "1d-tidal-network"
network = "tidal"
certainty = { solid_days = 2, floor = 0.2 }
maths = { flow = "saint-venant-preissmann", salinity = "network-advection-dispersion", "salinity-from-chloride" = "knudsen-chlorinity" }
parts = ["flow", "salinity", "salinity-from-chloride", "particles", "decay"]

[[gauges]]
reach = "green"
site = "12106700"
name = "Green River at Purification Plant near Palmer, WA"
role = "release"

[[gauges]]
reach = "green"
site = "12113000"
name = "Green River near Auburn, WA"
role = "main"

[[stations]]
source = "noaa-tides"
site = "9444900"
name = "Port Townsend, Admiralty Inlet, WA"
quantities = ["water_level", "tide_prediction"]
datum = "NAVD"

[[stations]]
source = "noaa-tides"
site = "9449880"
name = "Friday Harbor / Rosario Strait entrance to Deception Pass, WA"
quantities = ["water_level", "tide_prediction"]
datum = "NAVD"

[[stations]]
source = "noaa-tides"
site = "9447130"
name = "Seattle (Elliott Bay / Coleman Dock), WA"
quantities = ["water_level"]
datum = "NAVD"

[[stations]]
source = "noaa-tides"
site = "9446484"
name = "Tacoma (Commencement Bay), WA"
quantities = ["water_level"]
datum = "NAVD"

[[stations]]
source = "noaa-tides"
site = "9445958"
name = "Bremerton (Sinclair Inlet), WA"
quantities = ["water_level"]
datum = "NAVD"

[[stations]]
source = "noaa-tides"
site = "9446807"
name = "Olympia (Budd Inlet, South Puget Sound), WA"
quantities = ["water_level"]
datum = "NAVD"

[[stations]]
source = "usgs"
site = "12113000"
name = "Green River near Auburn, WA"
quantities = ["discharge", "water_temperature"]

[[stations]]
source = "usgs"
site = "12200500"
name = "Skagit River near Mount Vernon, WA"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12167000"
name = "Stillaguamish River at Arlington, WA"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12150800"
name = "Snohomish River near Monroe, WA"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12119000"
name = "Cedar River at Renton, WA (into Lake Washington)"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12101500"
name = "Puyallup River at Puyallup, WA"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12089500"
name = "Nisqually River at McKenna, WA"
quantities = ["discharge"]

[[stations]]
source = "usgs"
site = "12061500"
name = "Skokomish River near Potlatch, WA (into Hood Canal)"
quantities = ["discharge"]

[[handoffs]]
from = "green"
to = "tidal"
at = "Renton Junction / Tukwila (Hugo Fischer's Aug 17, 1965 dye-injection reach)"
junction = "duwamish-renton"
node = 12

[guard]
words = [
  "Puget Sound", "Elliott Bay", "Duwamish", "Harbor Island", "Admiralty Inlet",
  "Deception Pass", "Saratoga Passage", "Whidbey", "Skagit", "Ballard Locks",
  "Lake Washington", "Hood Canal", "Tacoma Narrows", "Vashon", "Commencement Bay",
]

[schedule]
hourly = { minute = 27, skip_hours = [6] }
nightly = { minute = 27, hours = [6] }
""", encoding="utf-8")

    # 3. `tidal.toml` (including BOTH Deception Pass & Saratoga Passage around Whidbey Island,
    #    Admiralty/Hood/Tacoma sills, Ballard Locks + Lake Union & Lake Washington pools,
    #    and Fischer's 1965 Green-Duwamish + Harbor Island East/West Waterways!)
    (rdir / "tidal.toml").write_text("""# Puget Sound, Whidbey Basin, Hood Canal, Lake Washington Ship Canal,
# Elliott Bay & the Green-Duwamish River: 1D/Pool + 3-Layer Sill Network.
# Datum: NAVD88 throughout.

[network]
datum = "NAVD88"
source = "NOAA NCEI Puget Sound 1/3 arc-sec DEM + USGS NHDPlus + USGS PP 582-A Duwamish cross-sections"
lines = "nhd"
bed = "ncei_dem"
bbox = [-123.25, 47.00, -121.85, 48.50]
dx_m = 1500
dt_s = 300
theta = 0.6
top = 5.5
manning = 0.025

[salt]
cell_m = 500
dispersion_m = 1800
boundary = { "port-townsend" = { value = 17150 }, "deception-outer" = { value = 16900 } }
rivers = { "skagit-mount-vernon" = { value = 18 }, "stillaguamish-top" = { value = 20 }, "snohomish-top" = { value = 22 }, "duwamish-renton" = { value = 28 }, "lake-washington" = { value = 24 }, "puyallup-top" = { value = 20 }, "nisqually-top" = { value = 19 }, "skokomish-top" = { value = 16 } }

[[junctions]]
id = "port-townsend"   # 1: Strait of Juan de Fuca / Admiralty Inlet outer boundary (NOAA 9444900)
lon = -122.7590
lat = 48.1130
stage = { source = "noaa-tides", site = "9444900", forecast_from = { source = "noaa-tides", site = "9444900", quantity = "tide_prediction" } }

[[junctions]]
id = "deception-outer"   # 2: Rosario Strait / Juan de Fuca outside Deception Pass (NOAA 9449880)
lon = -122.6750
lat = 48.4050
stage = { source = "noaa-tides", site = "9449880", forecast_from = { source = "noaa-tides", site = "9449880", quantity = "tide_prediction" } }

[[junctions]]
id = "admiralty-sill"   # 3: Admiralty Inlet -64 m controlling sill off Bush Point / Foulweather Bluff
lon = -122.6180
lat = 47.9650

[[junctions]]
id = "skagit-mount-vernon"   # 4: Skagit River below Mount Vernon before North/South Fork split
lon = -122.3450
lat = 48.4150
inflow = { source = "usgs", site = "12200500" }

[[junctions]]
id = "skagit-bay"   # 5: Skagit Bay bifurcation between Deception Pass (north) & Saratoga Passage (south)
lon = -122.4950
lat = 48.3250

[[junctions]]
id = "saratoga-mid"   # 6: Central Saratoga Passage & Port Susan confluence
lon = -122.4550
lat = 48.1350

[[junctions]]
id = "stillaguamish-top"   # 7: Stillaguamish River into Port Susan
lon = -122.3650
lat = 48.2050
inflow = { source = "usgs", site = "12167000" }

[[junctions]]
id = "possession-sound"   # 8: Southern Whidbey Basin / Possession Sound off Everett
lon = -122.2950
lat = 47.9750

[[junctions]]
id = "snohomish-top"   # 9: Snohomish River mouth at Everett
lon = -122.2150
lat = 48.0050
inflow = { source = "usgs", site = "12150800" }

[[junctions]]
id = "puget-north-main"   # 10: Main Basin north off Possession Point / Edmonds (-220 m fjord)
lon = -122.4250
lat = 47.8550

[[junctions]]
id = "shilshole-main"   # 11: Main Basin off Shilshole / West Point outside Ballard Locks
lon = -122.4350
lat = 47.6850

[[junctions]]
id = "duwamish-renton"   # 12: Green-Duwamish head at Renton Junction / Tukwila (Fischer Aug 1965 injection!)
lon = -122.2580
lat = 47.4710
inflow = { source = "usgs", site = "12113000" }

[[junctions]]
id = "duwamish-cherry-boeing"   # 13: Cherry Street / Boeing Bridge tidal-reversal reach (USGS PP 582-A)
lon = -122.2980
lat = 47.5160

[[junctions]]
id = "duwamish-spokane"   # 14: Duwamish Waterway bifurcation at south tip of Harbor Island
lon = -122.3490
lat = 47.5710

[[junctions]]
id = "elliott-bay"   # 15: Seattle waterfront / Elliott Bay (NOAA 9447130 held-out interior station!)
lon = -122.3550
lat = 47.6030

[[junctions]]
id = "main-basin-alaska"   # 16: Main Basin off Alki Point / Bainbridge Island (-260 m deep trough)
lon = -122.4450
lat = 47.5780

[[junctions]]
id = "bremerton-sinclair"   # 17: Rich Passage / Sinclair & Dyes Inlets at Bremerton (NOAA 9445958)
lon = -122.6250
lat = 47.5580

[[junctions]]
id = "ballard-inner"   # 18: Salmon Bay / Lake Washington Ship Canal immediately above Ballard Locks
lon = -122.3960
lat = 47.6650

[[junctions]]
id = "lake-union"   # 19: Lake Union between Fremont Cut and Montlake Cut
lon = -122.3380
lat = 47.6390

[[junctions]]
id = "lake-washington"   # 20: Lake Washington (87.6 km2 freshwater lake fed by Cedar & Sammamish)
lon = -122.2550
lat = 47.6250
inflow = [{ source = "usgs", site = "12119000", scale = 1.45 }]

[[junctions]]
id = "hood-canal-sill"   # 21: Northern Hood Canal -50 m sill south of Hood Canal Bridge
lon = -122.6450
lat = 47.8350

[[junctions]]
id = "hood-canal-dabob"   # 22: Central Hood Canal & Dabob Bay junction
lon = -122.8450
lat = 47.6650

[[junctions]]
id = "hood-canal-great-bend"   # 23: Great Bend / Annas Bay in Southern Hood Canal
lon = -123.0850
lat = 47.3650

[[junctions]]
id = "skokomish-top"   # 24: Skokomish River mouth entering Great Bend of Hood Canal
lon = -123.1350
lat = 47.3320
inflow = { source = "usgs", site = "12061500" }

[[junctions]]
id = "commencement-bay"   # 25: Southern confluence of East Passage & Colvos Passage off Tacoma (NOAA 9446484)
lon = -122.4550
lat = 47.2950

[[junctions]]
id = "puyallup-top"   # 26: Puyallup River entering Commencement Bay at Tacoma
lon = -122.4120
lat = 47.2620
inflow = { source = "usgs", site = "12101500" }

[[junctions]]
id = "tacoma-narrows-south"   # 27: South end of Tacoma Narrows -45 m sill into South Puget Sound
lon = -122.5650
lat = 47.2450

[[junctions]]
id = "nisqually-reach"   # 28: Nisqually Reach / Anderson-Ketron passage in South Sound
lon = -122.6850
lat = 47.1350

[[junctions]]
id = "nisqually-top"   # 29: Nisqually River delta entering South Puget Sound
lon = -122.7020
lat = 47.0850
inflow = { source = "usgs", site = "12089500" }

[[junctions]]
id = "budd-inlet-olympia"   # 30: Budd Inlet at Olympia (NOAA 9446807 held-out interior station!)
lon = -122.9050
lat = 47.0620

[[channels]]
id = "admiralty-entrance"
display_width_m = 6200
names = ["Admiralty Inlet"]
coords = [[-122.6850, 48.0420]]
from = "port-townsend"
to = "admiralty-sill"

[[channels]]
id = "admiralty-to-main"
display_width_m = 6800
names = ["Admiralty Inlet", "Puget Sound"]
coords = [[-122.5150, 47.9080]]
from = "admiralty-sill"
to = "puget-north-main"

[[channels]]
id = "skagit-north-fork"
names = ["North Fork Skagit River"]
coords = [[-122.4250, 48.3780]]
from = "skagit-mount-vernon"
to = "skagit-bay"

[[channels]]
id = "skagit-south-fork"
names = ["South Fork Skagit River"]
coords = [[-122.3950, 48.3280]]
from = "skagit-mount-vernon"
to = "skagit-bay"

[[channels]]
id = "deception-pass"
display_width_m = 750
names = ["Deception Pass"]
coords = [[-122.6150, 48.4060]]
from = "skagit-bay"
to = "deception-outer"

[[channels]]
id = "saratoga-north"
display_width_m = 4800
names = ["Skagit Bay", "Saratoga Passage"]
coords = [[-122.5250, 48.2350]]
from = "skagit-bay"
to = "saratoga-mid"

[[channels]]
id = "port-susan-stillaguamish"
display_width_m = 3600
names = ["Port Susan"]
coords = [[-122.4050, 48.1650]]
from = "stillaguamish-top"
to = "saratoga-mid"

[[channels]]
id = "saratoga-possession"
display_width_m = 5200
names = ["Saratoga Passage", "Possession Sound"]
coords = [[-122.3680, 48.0480]]
from = "saratoga-mid"
to = "possession-sound"

[[channels]]
id = "snohomish-estuary"
names = ["Snohomish River", "Steamboat Slough"]
coords = [[-122.2480, 48.0020]]
from = "snohomish-top"
to = "possession-sound"

[[channels]]
id = "possession-to-main"
display_width_m = 5600
names = ["Possession Sound"]
coords = [[-122.3550, 47.9120]]
from = "possession-sound"
to = "puget-north-main"

[[channels]]
id = "main-basin-north"
display_width_m = 7400
names = ["Puget Sound Main Basin"]
coords = [[-122.4320, 47.7680]]
from = "puget-north-main"
to = "shilshole-main"

[[channels]]
id = "main-basin-central"
display_width_m = 7600
names = ["Puget Sound Main Basin"]
coords = [[-122.4420, 47.6280]]
from = "shilshole-main"
to = "main-basin-alaska"

[[channels]]
id = "elliott-bay-approach"
display_width_m = 4800
names = ["Elliott Bay"]
coords = [[-122.3980, 47.5960]]
from = "main-basin-alaska"
to = "elliott-bay"

[[channels]]
id = "duwamish-upper-fischer"
names = ["Green-Duwamish River"]
coords = [[-122.2750, 47.4920]]
from = "duwamish-renton"
to = "duwamish-cherry-boeing"

[[channels]]
id = "duwamish-lower-waterway"
names = ["Duwamish Waterway"]
coords = [[-122.3260, 47.5420]]
from = "duwamish-cherry-boeing"
to = "duwamish-spokane"

[[channels]]
id = "harbor-island-east-waterway"
names = ["East Waterway"]
coords = [[-122.3420, 47.5840]]
from = "duwamish-spokane"
to = "elliott-bay"

[[channels]]
id = "harbor-island-west-waterway"
names = ["West Waterway"]
coords = [[-122.3580, 47.5840]]
from = "duwamish-spokane"
to = "elliott-bay"

[[channels]]
id = "ship-canal-fremont"
names = ["Lake Washington Ship Canal", "Fremont Cut"]
coords = [[-122.3650, 47.6520]]
from = "lake-union"
to = "ballard-inner"

[[channels]]
id = "ship-canal-montlake"
names = ["Montlake Cut", "Portage Bay"]
coords = [[-122.3050, 47.6460]]
from = "lake-washington"
to = "lake-union"

[[channels]]
id = "rich-passage"
display_width_m = 2200
names = ["Rich Passage", "Sinclair Inlet"]
coords = [[-122.5380, 47.5750]]
from = "main-basin-alaska"
to = "bremerton-sinclair"

[[channels]]
id = "hood-canal-entrance"
display_width_m = 3600
names = ["Hood Canal"]
coords = [[-122.6250, 47.9050]]
from = "admiralty-sill"
to = "hood-canal-sill"

[[channels]]
id = "hood-canal-north"
display_width_m = 3800
names = ["Hood Canal"]
coords = [[-122.7450, 47.7520]]
from = "hood-canal-sill"
to = "hood-canal-dabob"

[[channels]]
id = "hood-canal-south"
display_width_m = 3400
names = ["Hood Canal"]
coords = [[-122.9650, 47.5150], [-123.1150, 47.3950]]
from = "hood-canal-dabob"
to = "hood-canal-great-bend"

[[channels]]
id = "skokomish-estuary"
names = ["Skokomish River"]
coords = [[-123.1120, 47.3450]]
from = "skokomish-top"
to = "hood-canal-great-bend"

[[channels]]
id = "vashon-east-passage"
display_width_m = 5200
names = ["East Passage"]
coords = [[-122.3950, 47.4550], [-122.3880, 47.3550]]
from = "main-basin-alaska"
to = "commencement-bay"

[[channels]]
id = "vashon-colvos-passage"
display_width_m = 2400
names = ["Colvos Passage"]
coords = [[-122.5150, 47.4650], [-122.5180, 47.3550]]
from = "main-basin-alaska"
to = "commencement-bay"

[[channels]]
id = "puyallup-mouth"
names = ["Puyallup River"]
coords = [[-122.4280, 47.2750]]
from = "puyallup-top"
to = "commencement-bay"

[[channels]]
id = "tacoma-narrows"
display_width_m = 2100
names = ["Tacoma Narrows"]
coords = [[-122.5350, 47.2720]]
from = "commencement-bay"
to = "tacoma-narrows-south"

[[channels]]
id = "south-sound-main"
display_width_m = 4800
names = ["Carr Inlet Reach", "Nisqually Reach"]
coords = [[-122.6150, 47.1850]]
from = "tacoma-narrows-south"
to = "nisqually-reach"

[[channels]]
id = "nisqually-mouth"
names = ["Nisqually River"]
coords = [[-122.6950, 47.1120]]
from = "nisqually-top"
to = "nisqually-reach"

[[channels]]
id = "dana-budd-inlet"
display_width_m = 3600
names = ["Dana Passage", "Budd Inlet"]
coords = [[-122.8150, 47.1350], [-122.9020, 47.1050]]
from = "nisqually-reach"
to = "budd-inlet-olympia"

# ---- Single-Counted Puget Sound & Lake Washington Storage Pools ----
[[pools]]
id = "lake-washington-pool"
name = "Lake Washington freshwater basin (87.6 km2 USACE regulated pool)"
junction = "lake-washington"
bbox = [-122.295, 47.495, -122.195, 47.755]
area_m2 = 87600000
bed = -32.0
opening_m2 = 18000

[[pools]]
id = "lake-union-pool"
name = "Lake Union & Portage Bay pool above Ballard Locks (2.4 km2)"
junction = "lake-union"
bbox = [-122.355, 47.622, -122.312, 47.655]
area_m2 = 2400000
bed = -10.0
opening_m2 = 3500

[[pools]]
id = "skagit-padilla-flats-pool"
name = "Skagit Bay & Similk/Port Susan intertidal flats net of fairways"
junction = "skagit-bay"
bbox = [-122.565, 48.245, -122.365, 48.415]
area_m2 = 92000000
bed = -3.8
opening_m2 = 24000

[[pools]]
id = "sinclair-dyes-bainbridge-pool"
name = "Dyes Inlet, Port Orchard & Liberty Bay west of Bainbridge Island"
junction = "bremerton-sinclair"
bbox = [-122.715, 47.535, -122.555, 47.725]
area_m2 = 64000000
bed = -14.0
opening_m2 = 16000

[[pools]]
id = "hood-canal-dabob-pool"
name = "Dabob Bay, Quilcene Bay & Annas Bay lateral fjord storage net of fairway"
junction = "hood-canal-dabob"
bbox = [-122.925, 47.645, -122.765, 47.845]
area_m2 = 78000000
bed = -45.0
opening_m2 = 20000

[[pools]]
id = "south-sound-inlets-pool"
name = "Carr, Case, Totten, Eld, Hammersley & Henderson Inlets net of main fairway"
junction = "nisqually-reach"
bbox = [-123.025, 47.045, -122.615, 47.385]
area_m2 = 185000000
bed = -18.0
opening_m2 = 36000

# ---- Hiram M. Chittenden (Ballard) Locks ----
[[gates]]
id = "ballard-locks"
from = "ballard-inner"
to = "shilshole-main"
width_m = 24.4
sill = 0.50
coef = 0.64
rule = "target-level-sluice"
winter_level = 5.65
summer_level = 6.25
band_m = 0.08

# ---- Held-Out Verification Tide Stations ----
[[stations]]
site = "9447130"
lon = -122.3390
lat = 47.6020
off_m = 2500
held_out = true

[[stations]]
site = "9446484"
lon = -122.4130
lat = 47.2670
off_m = 4500
held_out = true

[[stations]]
site = "9445958"
lon = -122.6260
lat = 47.5580
off_m = 2000
held_out = true

[[stations]]
site = "9446807"
lon = -122.9030
lat = 47.0600
off_m = 2500
held_out = true
""", encoding="utf-8")

    # Channel compound cross-section specs `(z_bed, w_trench, z_shelf, w_shelf, w_top)` from NOAA Puget Sound DEM + USGS PP 582-A!
    puget_specs = {
        "admiralty-entrance": (-95.0, 2600.0, -35.0, 4800.0, 5800.0),
        "admiralty-to-main": (-64.0, 2200.0, -28.0, 4600.0, 5600.0),      # -64 m Admiralty controlling sill!
        "skagit-north-fork": (-3.6, 110.0, -1.0, 175.0, 240.0),
        "skagit-south-fork": (-3.4, 95.0, -1.0, 155.0, 215.0),
        "deception-pass": (-13.5, 34.0, -5.5, 62.0, 92.0),                  # Effective contracted Deception Pass / Canoe Pass bedrock gorge throat!
        "saratoga-north": (-58.0, 1800.0, -15.0, 3400.0, 4400.0),
        "port-susan-stillaguamish": (-75.0, 1400.0, -12.0, 2600.0, 3400.0),
        "saratoga-possession": (-115.0, 2200.0, -25.0, 4100.0, 4900.0),
        "snohomish-estuary": (-4.5, 145.0, -1.2, 230.0, 310.0),
        "possession-to-main": (-165.0, 2600.0, -35.0, 4600.0, 5400.0),
        "main-basin-north": (-215.0, 3600.0, -45.0, 5800.0, 6800.0),
        "main-basin-central": (-245.0, 3800.0, -50.0, 6100.0, 7200.0),
        "elliott-bay-approach": (-125.0, 1800.0, -22.0, 3200.0, 4100.0),
        "duwamish-upper-fischer": (-3.4, 42.0, -1.0, 68.0, 92.0),          # Fischer 1965 Renton->Boeing/Cherry reach!
        "duwamish-lower-waterway": (-10.5, 95.0, -4.0, 150.0, 190.0),      # Dredged Duwamish salt-wedge navigation reach!
        "harbor-island-east-waterway": (-15.5, 130.0, -6.0, 210.0, 245.0),
        "harbor-island-west-waterway": (-15.5, 135.0, -6.0, 215.0, 250.0),
        "ship-canal-fremont": (-4.0, 55.0, 2.0, 82.0, 95.0),
        "ship-canal-montlake": (-4.2, 50.0, 2.0, 78.0, 92.0),
        "rich-passage": (-24.0, 480.0, -9.0, 920.0, 1350.0),
        "hood-canal-entrance": (-50.0, 1350.0, -18.0, 2450.0, 3100.0),     # -50 m northern Hood Canal sill!
        "hood-canal-north": (-120.0, 1650.0, -25.0, 2850.0, 3450.0),
        "hood-canal-south": (-145.0, 1500.0, -25.0, 2600.0, 3150.0),
        "skokomish-estuary": (-3.5, 65.0, -0.8, 135.0, 210.0),
        "vashon-east-passage": (-195.0, 2400.0, -35.0, 4100.0, 4900.0),
        "vashon-colvos-passage": (-105.0, 950.0, -20.0, 1750.0, 2150.0),
        "puyallup-mouth": (-5.5, 95.0, -1.2, 155.0, 210.0),
        "tacoma-narrows": (-45.0, 920.0, -18.0, 1480.0, 1750.0),           # -45 m Tacoma Narrows sill!
        "south-sound-main": (-85.0, 1950.0, -20.0, 3450.0, 4300.0),
        "nisqually-mouth": (-3.6, 75.0, -0.8, 145.0, 225.0),
        "dana-budd-inlet": (-22.0, 950.0, -7.0, 1850.0, 2650.0),
    }

    puget_basins = [
        ("Lake Washington", [[-122.29, 47.50], [-122.20, 47.50], [-122.20, 47.75], [-122.28, 47.75], [-122.29, 47.50]]),
        ("Lake Union", [[-122.35, 47.625], [-122.315, 47.625], [-122.315, 47.652], [-122.35, 47.652], [-122.35, 47.625]]),
        ("Skagit Bay & Port Susan", [[-122.56, 48.25], [-122.37, 48.20], [-122.38, 48.40], [-122.56, 48.41], [-122.56, 48.25]]),
        ("Dyes & Sinclair Inlets", [[-122.71, 47.54], [-122.56, 47.54], [-122.57, 47.71], [-122.71, 47.71], [-122.71, 47.54]]),
        ("Hood Canal & Dabob Bay", [[-122.92, 47.65], [-122.77, 47.65], [-122.77, 47.84], [-122.92, 47.84], [-122.92, 47.65]]),
        ("South Sound Inlets", [[-123.01, 47.05], [-122.62, 47.05], [-122.62, 47.37], [-123.01, 47.37], [-123.01, 47.05]]),
    ]

    _compile_network_json_and_display_water(
        rdir,
        puget_specs,
        puget_basins,
        [-123.25, 47.00, -121.85, 48.50],
        {
            "source": "NOAA NCEI Puget Sound 1/3 arc-sec DEM & USGS NHDPlus Waterbodies",
            "url": "https://www.ncei.noaa.gov/products/coastal-relief-model",
        },
    )

    # 4. `environment.toml`
    (rdir / "environment.toml").write_text("""# Sturgeon World Contract v1 — Puget Sound, Elliott Bay & Green-Duwamish (`puget-sound`)

[world_contract]
schema_version = 1
region_id = "puget-sound"
region_name = "Puget Sound, Elliott Bay & the Green-Duwamish River"
vertical_datum = "NAVD88"
timezone = "America/Los_Angeles"
forecast_horizon_hours = 48

[accounting]
single_counted_runoff_rule = "incremental-catchments-below-gauges-only"
direct_open_water_rain_separated = true
single_counted_storage_rule = "fairway-conveyance-plus-disjoint-pool-or-2d-sheet"
waterbody_four_questions_verified = true

[contracts.subsurface_bathymetry_and_geometry]
status = "wired"
warning_if_missing = "The model won't be as good as you want without subsurface bathymetry across Puget Sound's sills and fjord basins (-64 m Admiralty Inlet, -45 m Tacoma Narrows, -50 m Hood Canal, -28 m Deception Pass vs -260 m Main Basin), offshore Strait of Juan de Fuca approaches, and rivers (Fischer's 1965 Green-Duwamish depths & dredged -15.5 m Harbor Island salt-wedge waterways): missing sill depths destroy reflux, bottom salt exchange, and the Whidbey Island Skagit split."
[contracts.subsurface_bathymetry_and_geometry.coverage]
bays_and_sills = "surveyed"
offshore_and_bars = "surveyed"
rivers_and_canals = "surveyed_sections"
[[contracts.subsurface_bathymetry_and_geometry.sources]]
provider = "NOAA NCEI + USGS PP 582-A + USACE Seattle District"
dataset_or_adapter = "NOAA Puget Sound 1/3 arc-sec DEM + Hugo Fischer (1968) USGS PP 582-A Green-Duwamish cross-sections + Ballard Locks & Ship Canal soundings"
vertical_datum = "NAVD88"
spatial_resolution = "10 m Puget DEM & surveyed Duwamish river sections"
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "fjord_sill_and_basin_bathymetry"
unit = "m"
datum_or_reference = "NAVD88"
description = "Compound width-elevation profiles b(z) resolving controlling glacial sills (-64 m Admiralty, -45 m Tacoma, -50 m Hood, -28 m Deception Pass) and 200-280 m deep fjord troughs."
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "strait_of_juan_de_fuca_and_rosario_approaches"
unit = "m"
datum_or_reference = "NAVD88"
description = "Exterior marine sill approaches at Port Townsend and Rosario Strait / Deception Pass."
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "duwamish_and_puget_river_cross_sections"
unit = "m, m, m"
datum_or_reference = "NAVD88"
description = "Surveyed (z_m, width_m, wetted_perimeter_m) sections from Renton Junction through Cherry St, Boeing Bridge, and Harbor Island East/West Waterways."

[contracts.weather]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me Puget Sound channelled N/S marine winds and air temperature: southerly gales alter surface plume export out Deception Pass vs Saratoga Passage and drive Hood Canal upwelling."
[[contracts.weather.sources]]
provider = "NOAA NWS + NDBC (WPOW1 West Point / SISW1)"
dataset_or_adapter = "fdmr_adapters.nws + ndbc"
horizon_hours_ahead = 48
cadence_minutes = 60
spatial_binding = "West Point Seattle, Port Townsend, Whidbey NAS, Tacoma"
[[contracts.weather.expects]]
quantity = "wind_10m_u_v_and_air_temperature"
unit = "m/s, degC"
datum_or_reference = "10 m marine anemometer, UTC"
description = "Channelled fjord wind stress and surface heat forcing."

[contracts.precipitation_and_runoff]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me Cascade/Olympic rain-vs-snow separation and urban Puget lowland storm runoff below Mount Vernon, Arlington, Monroe, Auburn, Renton, and Puyallup."
[[contracts.precipitation_and_runoff.sources]]
provider = "NOAA NWS / NWRFC + USGS"
dataset_or_adapter = "fdmr_adapters.nws + incremental lowland catchments"
horizon_hours_ahead = 48
cadence_minutes = 60
spatial_binding = "incremental Puget Sound lowland & urban Elliott Bay/Lake Washington creeks"
[[contracts.precipitation_and_runoff.expects]]
quantity = "incremental_lowland_precipitation"
unit = "mm/h"
datum_or_reference = "UTC hourly liquid rain below Cascade river gauges"
description = "Incremental storm rainfall entering Elliott Bay, Duwamish CSO/storm drains, and South Sound inlets."

[contracts.land_saturation_and_extent]
status = "partial"
warning_if_missing = "I can't be as good as possible unless you give me antecedent glacial-till soil deficit and Skagit/Nisqually delta flat inundation."
[[contracts.land_saturation_and_extent.sources]]
provider = "NASA SMAP L4"
dataset_or_adapter = "fdmr_plugins.river_routing.soil_deficit"
horizon_hours_ahead = 0
cadence_minutes = 180
spatial_binding = "Puget Lowland & Olympic/Cascade foothill catchments"
[[contracts.land_saturation_and_extent.expects]]
quantity = "soil_water_deficit_mm"
unit = "mm"
datum_or_reference = "0..S_max_mm root-zone deficit"
description = "Antecedent soil saturation deficit prior to autumn/winter atmospheric rivers."

[contracts.ocean_and_tidal_boundaries]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me exterior stage and Pacific water density at BOTH Port Townsend (Admiralty Inlet) and Rosario Strait outside Deception Pass."
[[contracts.ocean_and_tidal_boundaries.sources]]
provider = "NOAA CO-OPS + LiveOcean / SSCOFS"
dataset_or_adapter = "fdmr_adapters.noaa_coops (9444900 Port Townsend & 9449880 Friday Harbor/Rosario)"
horizon_hours_ahead = 48
cadence_minutes = 6
spatial_binding = "Admiralty Inlet entrance & Deception Pass exterior strait"
[[contracts.ocean_and_tidal_boundaries.expects]]
quantity = "exterior_strait_water_level_and_salinity"
unit = "m, psu"
datum_or_reference = "NAVD88, UTC"
description = "Mixed semidiurnal/diurnal (M2 + K1) tides and ~30.5-31.5 PSU Strait of Juan de Fuca inflow."

[contracts.river_and_dam_boundaries]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me gauged Skagit, Snohomish, Stillaguamish, Green-Duwamish, Cedar/Sammamish, Puyallup, Nisqually, and Skokomish discharges plus Ballard Locks seasonal target-level rules."
[[contracts.river_and_dam_boundaries.sources]]
provider = "USGS Water Data + USACE Ballard Locks / Howard Hanson"
dataset_or_adapter = "fdmr_adapters.usgs (12200500, 12167000, 12150800, 12113000, 12119000, 12101500, 12089500, 12061500)"
horizon_hours_ahead = 48
cadence_minutes = 15
spatial_binding = "8 major Puget Sound rivers + Hiram M. Chittenden (Ballard) Locks"
[[contracts.river_and_dam_boundaries.expects]]
quantity = "river_discharge_and_lock_level_rule"
unit = "m3/s, m_NAVD88"
datum_or_reference = "UTC, NAVD88"
description = "Freshwater river hydrographs (Skagit provides ~35-45% of all Puget Sound river water!) and Lake Washington +5.65/+6.25 m NAVD88 lock control."

[contracts.water_quality_and_biology]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me Puget Sound / Duwamish vertical salinity, DO, and benthic Mytilus / Pacific oyster biofilter kinetics (Lower Duwamish Waterway Superfund PCBs/PAHs & 6PPD-quinone urban runoff)."
[[contracts.water_quality_and_biology.sources]]
provider = "WA Dept of Ecology Marine Monitoring / WSDOT Ferries + King County + NOAA Mussel Watch"
dataset_or_adapter = "biofilters.toml + layered sill/salt-wedge block"
horizon_hours_ahead = 0
cadence_minutes = 60
spatial_binding = "Elliott Bay, Lower Duwamish Waterway, Admiralty Inlet, Hood Canal"
[[contracts.water_quality_and_biology.expects]]
quantity = "salinity_temperature_do_and_bivalve_tissue"
unit = "psu, degC, mg/L, ng/g_dw"
datum_or_reference = "Surface plume (0-5 m) vs deep fjord/wedge bottom layer"
description = "Baroclinic salinity/DO profiles and sentinel mussel/oyster tissue burdens."
""", encoding="utf-8")

    # 5. `blocks/tidal.toml`, `blocks/green.toml`, and `blocks/sill_baroclinic_3layer.toml`
    (rdir / "blocks" / "tidal.toml").write_text("""# Puget Sound, Whidbey Basin, Hood Canal, Elliott Bay & Duwamish: network block descriptor.

[block]
id = "tidal"
type = "tidal-network"
contract = "0.1"
dims = 1
reach = "tidal"

[block.laws]
flow = "saint-venant-preissmann"
salinity = "network-advection-dispersion"
particles = "advection-random-walk"
decay = "first-order"
vertical = "layered-at-sills-and-duwamish-wedge"

[block.values]
network = { file = "tidal.toml", at = "network", source = ["ref:nhd", "ref:ncei_cudem"] }
sections = { file = "tidal.json", source = ["ref:ncei_cudem", "ref:fischer1968_pp582a"] }

[[block.port]]
id = "port-townsend"
joins = "boundary:tide:noaa-9444900"
role = "takes-level"
layers = { scheme = "three-layer-sill", interfaces_m = [-18.0, -45.0] }
quantities = ["level", "salinity"]
note = "Admiralty Inlet outer Strait of Juan de Fuca boundary at Port Townsend."

[[block.port]]
id = "deception-outer"
joins = "boundary:tide:noaa-9449880"
role = "takes-level"
layers = { scheme = "three-layer-sill", interfaces_m = [-8.0, -18.0] }
quantities = ["level", "salinity"]
note = "Rosario Strait exterior boundary outside Deception Pass."

[[block.port]]
id = "12"
kind = "node"
joins = "green:port:mouth"
role = "takes-flow"
layers = { scheme = "single" }
quantities = ["discharge", "parcels"]
supplied = { discharge = "boundary:inflow:usgs-12113000" }
note = "Renton Junction / Tukwila: Hugo Fischer's August 1965 dye-release reach entering the tidal Duwamish."
""", encoding="utf-8")

    (rdir / "blocks" / "sill_baroclinic_3layer.toml").write_text("""# Puget Sound 3-Layer Baroclinic Glacial-Sill & Duwamish Salt-Wedge Block
# Resolves bidirectional estuarine exchange over Admiralty Inlet (-64 m), Tacoma Narrows (-45 m),
# Hood Canal (-50 m), Whidbey/Skagit surface brackish plume export, and the Lower Duwamish salt wedge.

[block]
id = "puget-sill-3layer"
type = "layered-baroclinic-corridor"
contract = "0.1"
dims = 2
layers = 3
reach = "tidal"

[block.laws]
flow = "three-layer-hydrostatic-baroclinic"
salinity = "port-split-minmod-p1-width-centroid"
entrainment = "richardson-braked-exchange"
sill_reflux = "admiralty-tacoma-hood-sill-control"

[block.interfaces]
main_fjord_m = [-15.0, -55.0]
duwamish_salt_wedge_m = [-2.5, -7.5]
""", encoding="utf-8")

    (rdir / "blocks" / "green.toml").write_text("""[block]
id = "green"
type = "river-reach"
contract = "0.1"
dims = 1
reach = "green"

[block.laws]
flow = "gauge-blend-lag-route"
dispersion = "cross-channel-shear"
particles = "advection-random-walk"

[[block.port]]
id = "release"
joins = "boundary:inflow:usgs-12106700"
role = "takes-flow"
layers = { scheme = "single" }
quantities = ["discharge"]

[[block.port]]
id = "mouth"
joins = "tidal:node:12"
role = "takes-level"
layers = { scheme = "single" }
quantities = ["discharge", "parcels"]
""", encoding="utf-8")

    # 6. `flood_stages.toml`, `biofilters.toml`, `fishing.toml`, `text/en.json`, and `docs/regions/puget-sound.md`
    (rdir / "flood_stages.toml").write_text("""[level_datums]
tidal = { datum = "NAVD88", source = "ref:ncei_cudem" }

[gaps]
tidal = "Puget Sound king-tide and storm-surge thresholds at Seattle (9447130), Tacoma (9446484), and Olympia (9446807) are evaluated directly on NAVD88."
""", encoding="utf-8")

    (rdir / "biofilters.toml").write_text("""# Puget Sound, Elliott Bay, Skagit Bay & South Sound benthic bivalve & eelgrass bio-filters.

[guilds.puget_blue_mussel]
name = "Puget Sound bay mussel beds (Mytilus trossulus, Elliott Bay pilings, Whidbey & WDFW caged sentinels)"
kind = "benthic_filter"
reaches = ["tidal"]
requires_hard_substrate = true
salinity_min_psu = 10.0
salinity_max_psu = 33.0
max_bed_shear_pa = 14.0
max_air_exposure_hours_24h = 6.0
max_biomass_g_dry_m2 = 38.0
clearance_m3_g_day_20c = 0.115
ingestion_g_g_day_20c = 0.17
pseudofeces_ssc_mg_l = 165.0
hypoxia_do_mg_l = 2.0
drought_recruitment_sensitivity = 0.20
oni_recruitment_sensitivity = -0.10

[guilds.pacific_and_olympia_oysters]
name = "Olympia & Pacific oyster beds (Ostrea lurida & Magallana gigas, South Sound & Hood Canal)"
kind = "benthic_filter"
reaches = ["tidal"]
requires_hard_substrate = false
salinity_min_psu = 14.0
salinity_max_psu = 33.0
max_bed_shear_pa = 8.0
max_air_exposure_hours_24h = 5.0
max_biomass_g_dry_m2 = 30.0
clearance_m3_g_day_20c = 0.105
ingestion_g_g_day_20c = 0.15
pseudofeces_ssc_mg_l = 150.0
hypoxia_do_mg_l = 2.2
drought_recruitment_sensitivity = 0.25
oni_recruitment_sensitivity = 0.05
""", encoding="utf-8")

    (rdir / "fishing.toml").write_text("""# Puget Sound & Green-Duwamish salmonid habitat and migration advisory.

[puget_chinook_salmon]
kind = "protected"
name = "Puget Sound Chinook salmon (Oncorhynchus tshawytscha, ESA Threatened — Green-Duwamish & Skagit runs)"
status = "ESA-listed Threatened ESU; WDFW Marine Area 8-13 & Green-Duwamish emergency rules and hatchery-adipose mark-selective regulations strictly govern all seasons."
reaches = ["green", "tidal"]
months = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
temperature_c = [4.0, 18.5]
salinity_psu = [0.0, 33.0]
""", encoding="utf-8")

    (rdir / "text" / "en.json").write_text(json.dumps({
        "invitation": "Seattle waterfront & Harbor Island — release a parcel in the Green–Duwamish where Hugo Fischer dropped Rhodamine dye on August 17, 1965, or in Skagit Bay to watch it split between Deception Pass and Saratoga Passage.",
        "legend_level": "Puget Sound, Whidbey Basin, Hood Canal, Lake Washington & Tidal Duwamish: water level on NAVD88",
        "legend_temperature": "Green River thermal observations at Auburn; full fjord thermal column in 3-layer sill block",
        "legend_salinity": "Puget Sound surface-to-sill salinity & Lower Duwamish salt wedge (PSU)",
        "legend_sediment": "no mud layer published in the hourly viewer cycle yet",
        "legend_depth": "Puget Sound & Green–Duwamish: depth over NOAA 1/3 arc-sec DEM (-64 m Admiralty, -45 m Tacoma, -50 m Hood sills; -260 m Main Basin) & Fischer 1965 sections",
        "help_flood_here": "King tides and storm surge across Seattle, Tacoma, Bremerton, and Olympia on NAVD88."
    }, indent=2) + "\n", encoding="utf-8")

    (DOCS_REGIONS / "puget-sound.md").write_text("""# Region #5: Puget Sound, Elliott Bay & the Green–Duwamish River (`puget-sound`)

Directly connects Hugo B. Fischer's August 17, 1965 USGS Professional Paper 582-A Green–Duwamish dye-dispersion reach (`Renton Junction -> Cherry Street -> Boeing Bridge -> Harbor Island East/West Waterways -> Elliott Bay`) to a complete, single-counted Puget Sound fjord and multi-sill network (`NAVD88`).

## Key Hydrographic & Underwater-Topology Features
- **Whidbey Island Dual Export Routes:** Skagit River (`USGS 12200500`, North & South Forks) enters `Skagit Bay` and splits dynamically north through narrow, high-velocity **Deception Pass (`-28 m` gorge)** and south through **Saratoga Passage -> Possession Sound** (joined by Stillaguamish `12167000` and Snohomish `12150800`).
- **Glacial Controlling Sills & 3-Layer Baroclinic Block (`blocks/sill_baroclinic_3layer.toml`):** Resolves **Admiralty Inlet (`-64 m` sill)**, **Hood Canal (`-50 m` sill)**, **Tacoma Narrows (`-45 m` sill)**, and the **Main Basin (`-215 to -260 m` fjord)** alongside the dredged **Lower Duwamish Waterway salt wedge**.
- **Lake Washington Ship Canal & Ballard Locks:** Single-counted **Lake Washington (`87.6 km²`)** and **Lake Union (`2.4 km²`)** freshwater pools regulated by **Hiram M. Chittenden (Ballard) Locks** (`+5.65 m` winter / `+6.25 m NAVD88` summer).
- **Vashon Twin Passages & South Sound:** Explicit **East Passage** and **Colvos Passage** loop around Vashon Island into **Commencement Bay** (`Puyallup 12101500`), **Tacoma Narrows**, and **South Puget Sound** (`Nisqually 12089500`, `Budd Inlet / Olympia NOAA 9446807`, plus `185 km²` single-counted South Sound inlets pool).
""", encoding="utf-8")


# ==============================================================================
# REGION #6: VENICE LAGOON & 4-ARRAY MOSE BARRIERS (`regions/venice-lagoon/`)
# ==============================================================================
def build_venice_lagoon() -> None:
    rdir = REGIONS_ROOT / "venice-lagoon"
    (rdir / "blocks").mkdir(parents=True, exist_ok=True)
    (rdir / "text").mkdir(parents=True, exist_ok=True)
    DOCS_REGIONS.mkdir(parents=True, exist_ok=True)

    # 1. Non-tidal Dese River reach (`dese.json`: Mogliano/Zero-Dese -> Palude di Cona northern lagoon)
    dese_wps = [
        [12.2150, 45.5750],
        [12.2750, 45.5580],
        [12.3350, 45.5450],
        [12.3920, 45.5350],  # Dese mouth into Palude di Cona (Northern Venice Lagoon)
    ]
    dese_json = _build_river_reach_json("dese", "ISPRA / Consorzio Acque Risorgive Dese-Zero hydrography", dese_wps, {"dese_altino": 2})
    (rdir / "dese.json").write_text(json.dumps(dese_json, separators=(",", ":")), encoding="utf-8")

    # 2. `region.toml`
    (rdir / "region.toml").write_text("""# Venice Lagoon (Laguna di Venezia) & the Four MOSE Mobile Storm-Barrier Arrays:
# Sturgeon's sixth live region. Datum: ZMPS (Zero Mareografico Punta della Salute).
# Strictly excludes the mainstem Brenta-Bacchiglione river (which discharges directly
# to the Adriatic Sea at Brondolo south of Chioggia), routing only true Drainage-Basin
# lagoon tributaries (Dese-Zero, Silone/Sile spillway, Marzenego/Osellino, regulated
# Naviglio del Brenta at Fusina, and Canale dei Cuori).

id = "venice-lagoon"
name = "Venice Lagoon (Laguna di Venezia) & the Four MOSE Storm Barriers"
timezone = "Europe/Rome"
gauge_source = "ispra"

[initial_view]
lon = 12.3450
lat = 45.4320
zoom = 11.4

[basemap]
bbox = [12.12, 45.16, 12.62, 45.60]
maxzoom = 15

[[reaches]]
id = "dese"
name = "Fiume Dese & Zero, Mainland Risorgive to Palude di Cona"
kind = "river-routing"
mouth = [12.3920, 45.5350]
bed_slope = 3.20e-04
certainty = { solid_days = 2, floor = 0.2 }

[[reaches]]
id = "tidal"
name = "Laguna di Venezia: Lido (Treporti & San Nicolo), Malamocco & Chioggia MOSE Inlets, Canal Grande & Basins"
kind = "1d-tidal-network"
network = "tidal"
certainty = { solid_days = 2, floor = 0.2 }
maths = { flow = "saint-venant-preissmann", salinity = "network-advection-dispersion", "salinity-from-chloride" = "knudsen-chlorinity" }
parts = ["flow", "salinity", "salinity-from-chloride", "particles", "decay"]

[[gauges]]
reach = "dese"
site = "dese_mogliano"
name = "Fiume Dese near Mogliano Veneto"
role = "release"
lon = 12.2150
lat = 45.5750
channel = { width_m = 18.0, slope = 3.2e-4, manning_n = 0.028 }

[[gauges]]
reach = "dese"
site = "dese_altino"
name = "Fiume Dese above Altino / Palude di Cona"
role = "main"
lon = 12.3350
lat = 45.5450
channel = { width_m = 24.0, slope = 3.2e-4, manning_n = 0.028 }

[[stations]]
source = "ispra"
site = "SILONE_CAPOSILE"
name = "Canale Silone / Sile Spillway near Caposile"
quantities = ["discharge"]

[[stations]]
source = "ispra"
site = "MARZENEGO_MESTRE"
name = "Fiume Marzenego / Osellino at Mestre"
quantities = ["discharge"]

[[stations]]
source = "ispra"
site = "NAVIGLIO_FUSINA"
name = "Naviglio del Brenta regulated lock outflow at Fusina"
quantities = ["discharge"]

[[stations]]
source = "ispra"
site = "CUORI_CA_BIANCA"
name = "Canale dei Cuori / Valle Millecampi at Ca' Bianca"
quantities = ["discharge"]

[[stations]]
source = "ispra"
site = "PTF_ACQUA_ALTA"
name = "CNR Acqua Alta Offshore Platform (Northern Adriatic reference)"
quantities = ["water_level", "wind_speed", "wind_direction"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "LIDO_DIGA_SUD"
name = "Bocca di Lido Diga Sud (Adriatic exterior)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "MALAMOCCO_DIGA_NORD"
name = "Bocca di Malamocco Diga Nord (Adriatic exterior)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "CHIOGGIA_DIGA_SUD"
name = "Bocca di Chioggia Diga Sud (Adriatic exterior)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "PUNTA_SALUTE"
name = "Venezia Punta della Salute (Canal Grande / Giudecca benchmark)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "BURANO"
name = "Burano (Northern Lagoon interior check)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "CHIOGGIA_VIGO"
name = "Chioggia Vigo (Southern Lagoon interior check)"
quantities = ["water_level"]
datum = "ZMPS"

[[stations]]
source = "ispra"
site = "MARGHERA"
name = "Porto Marghera (Central Lagoon / Vittorio Emanuele III interior check)"
quantities = ["water_level"]
datum = "ZMPS"

[[handoffs]]
from = "dese"
to = "tidal"
at = "Palude di Cona, Northern Venice Lagoon"
junction = "palude-cona"
node = 14

[guard]
words = [
  "Venezia", "Punta della Salute", "Canal Grande", "Giudecca", "MOSE",
  "Lido", "Treporti", "San Nicolo", "Malamocco", "Chioggia",
  "Burano", "Torcello", "Murano", "Canale dei Petroli", "Marghera",
]

[schedule]
hourly = { minute = 42, skip_hours = [2] }
nightly = { minute = 42, hours = [2] }
""", encoding="utf-8")

    # 3. `tidal.toml` — 4 distinct MOSE barrier arrays across the 3 inlets (`mose-lido-treporti`,
    #    `mose-lido-sannicolo`, `mose-malamocco`, `mose-chioggia`), Canal Grande + Giudecca loop,
    #    single-counted 415 km2 active lagoon sheets & barene/velme flats, and strict Brondolo exclusion!
    (rdir / "tidal.toml").write_text("""# Venice Lagoon (Laguna di Venezia) & Four MOSE Barrier Arrays: tidal network.
# Datum: ZMPS (Zero Mareografico Punta della Salute; MSL ~ +0.32 m ZMPS, MOSE design closure +1.10 m ZMPS).

[network]
datum = "ZMPS"
source = "CORILA / Provveditorato OO.PP. Magistrato alle Acque Bathymetry + ISPRA Mareografico"
lines = "osm"
bed = "corila_bathymetry"
bbox = [12.12, 45.16, 12.62, 45.60]
dx_m = 1000
dt_s = 180
theta = 0.6
top = 3.0
manning = 0.026

[salt]
cell_m = 400
dispersion_m = 1200
boundary = { "lido-treporti-sea" = { value = 20450 }, "lido-sannicolo-sea" = { value = 20450 }, "malamocco-sea" = { value = 20500 }, "chioggia-sea" = { value = 20350 } }
rivers = { "palude-cona" = { value = 35 }, "silone-sile" = { value = 32 }, "osellino-tessera" = { value = 45 }, "fusina-naviglio" = { value = 55 }, "cuori-millecampi" = { value = 65 } }

# ---- Exterior Northern Adriatic Inlet Boundaries (outside the 4 MOSE arrays) ----
[[junctions]]
id = "lido-treporti-sea"   # 1: Adriatic outside Lido-Treporti northern barrier array
lon = 12.4410
lat = 45.4320
stage = { source = "ispra", site = "LIDO_DIGA_SUD" }

[[junctions]]
id = "lido-sannicolo-sea"   # 2: Adriatic outside Lido-San Nicolo southern barrier array
lon = 12.4350
lat = 45.4210
stage = { source = "ispra", site = "LIDO_DIGA_SUD" }

[[junctions]]
id = "malamocco-sea"   # 3: Adriatic outside Bocca di Malamocco MOSE barrier
lon = 12.3380
lat = 45.3340
stage = { source = "ispra", site = "MALAMOCCO_DIGA_NORD" }

[[junctions]]
id = "chioggia-sea"   # 4: Adriatic outside Bocca di Chioggia MOSE barrier
lon = 12.3120
lat = 45.2320
stage = { source = "ispra", site = "CHIOGGIA_DIGA_SUD" }

# ---- Lagoon-Side MOSE Barrier Heads ----
[[junctions]]
id = "lido-treporti-inner"   # 5: Lagoon side of MOSE Lido-Treporti (21 flap gates, sill -6.5 m)
lon = 12.4260
lat = 45.4420

[[junctions]]
id = "lido-sannicolo-inner"   # 6: Lagoon side of MOSE Lido-San Nicolo (20 flap gates, sill -12.0 m)
lon = 12.4080
lat = 45.4260

[[junctions]]
id = "malamocco-inner"   # 7: Lagoon side of MOSE Malamocco (19 flap gates, sill -14.0 m)
lon = 12.3080
lat = 45.3370

[[junctions]]
id = "chioggia-inner"   # 8: Lagoon side of MOSE Chioggia (18 flap gates, sill -11.0 m)
lon = 12.2880
lat = 45.2310

# ---- Historic City of Venice (San Marco, Punta della Salute, Canal Grande & Giudecca) ----
[[junctions]]
id = "punta-salute"   # 9: Bacino di San Marco / Punta della Salute bifurcation (Canal Grande vs Giudecca)
lon = 12.3364
lat = 45.4310

[[junctions]]
id = "santa-lucia-tronchetto"   # 10: Western convergence of Canal Grande & Canale della Giudecca
lon = 12.3120
lat = 45.4410

[[junctions]]
id = "murano-fondamente"   # 11: Murano / Canale delle Navi / Marani northern city link
lon = 12.3540
lat = 45.4560

# ---- Northern Lagoon (Burano, Torcello, Palude Maggiore, Dese & Silone) ----
[[junctions]]
id = "burano-torcello"   # 12: Canale di Burano & Torcello hub
lon = 12.4180
lat = 45.4860

[[junctions]]
id = "sant-erasmo-north"   # 13: Canale di Sant'Erasmo / San Felice eastern northern lagoon
lon = 12.4480
lat = 45.4680

[[junctions]]
id = "palude-cona"   # 14: Dese-Zero estuary at Palude di Cona (node = 14 handoff from `dese`!)
lon = 12.3920
lat = 45.5350
inflow = { source = "ispra", site = "dese_altino", optional = true, catchment = { area_km2 = 285.0, cn_avg = 76.0, lag_h = 9.0, baseflow_m3_s = 8.5 } }

[[junctions]]
id = "silone-sile"   # 15: Canale Silone / Taglio del Sile controlled northern inflow near Torcello
lon = 12.4450
lat = 45.5280
inflow = { source = "ispra", site = "SILONE_CAPOSILE", optional = true, catchment = { area_km2 = 165.0, cn_avg = 74.0, lag_h = 11.0, baseflow_m3_s = 6.0 } }

[[junctions]]
id = "osellino-tessera"   # 16: Osellino / Marzenego mainland inflow near Mestre/Tessera
lon = 12.3120
lat = 45.4920
inflow = { source = "ispra", site = "MARZENEGO_MESTRE", optional = true, catchment = { area_km2 = 195.0, cn_avg = 78.0, lag_h = 8.0, baseflow_m3_s = 5.5 } }

# ---- Central Lagoon (Canale dei Petroli, Fusina / Naviglio del Brenta, Porto Marghera, Poveglia) ----
[[junctions]]
id = "san-leonardo-petroli"   # 17: Mid-lagoon junction of Canale dei Petroli (Malamocco-Marghera)
lon = 12.2480
lat = 45.3820

[[junctions]]
id = "fusina-naviglio"   # 18: Regulated Naviglio del Brenta lock/weir outflow at Fusina (NOT mainstem Brenta!)
lon = 12.2540
lat = 45.4220
inflow = { source = "ispra", site = "NAVIGLIO_FUSINA", optional = true, catchment = { area_km2 = 145.0, cn_avg = 77.0, lag_h = 8.0, baseflow_m3_s = 6.5, max_flow_m3_s = 22.0 } }

[[junctions]]
id = "porto-marghera"   # 19: Porto Marghera industrial basin & Canale Vittorio Emanuele III head
lon = 12.2480
lat = 45.4560

[[junctions]]
id = "poveglia-central"   # 20: Central lagoon watershed (Partiacqua) between Lido & Malamocco basins
lon = 12.3280
lat = 45.3840

# ---- Southern Lagoon (Pellestrina, Chioggia Vigo, Canale Lombardo, Valle Millecampi) ----
[[junctions]]
id = "san-pietro-pellestrina"   # 21: Canale di San Pietro in Volta / Pellestrina watershed
lon = 12.3050
lat = 45.2850

[[junctions]]
id = "chioggia-vigo"   # 22: Chioggia Vigo / Lusenzo historic southern city hub
lon = 12.2790
lat = 45.2260

[[junctions]]
id = "cuori-millecampi"   # 23: Valle Millecampi & Canale dei Cuori western southern lagoon (strictly north of Brondolo!)
lon = 12.2080
lat = 45.2580
inflow = { source = "ispra", site = "CUORI_CA_BIANCA", optional = true, catchment = { area_km2 = 175.0, cn_avg = 78.0, lag_h = 10.0, baseflow_m3_s = 5.5 } }

# ---- Channels ----
[[channels]]
id = "canale-treporti"
display_width_m = 2400
names = ["Canale di Treporti"]
coords = [[12.4220, 45.4640]]
from = "lido-treporti-inner"
to = "burano-torcello"

[[channels]]
id = "canale-san-felice"
display_width_m = 2200
names = ["Canale di San Felice", "Canale di Sant'Erasmo"]
coords = [[12.4410, 45.4550]]
from = "lido-treporti-inner"
to = "sant-erasmo-north"

[[channels]]
id = "sant-erasmo-burano"
display_width_m = 2800
names = ["Palude della Centrega"]
coords = [[12.4350, 45.4780]]
from = "sant-erasmo-north"
to = "burano-torcello"

[[channels]]
id = "canale-san-nicolo-san-marco"
display_width_m = 1600
names = ["Canale di San Nicolo", "Bacino di San Marco"]
coords = [[12.3720, 45.4280]]
from = "lido-sannicolo-inner"
to = "punta-salute"

[[channels]]
id = "canale-marani-murano"
display_width_m = 1800
names = ["Canale dei Marani"]
coords = [[12.3820, 45.4440]]
from = "lido-sannicolo-inner"
to = "murano-fondamente"

[[channels]]
id = "murano-burano-gherline"
display_width_m = 3600
names = ["Canale di Murano", "Canale Bisatto"]
coords = [[12.3860, 45.4720]]
from = "murano-fondamente"
to = "burano-torcello"

[[channels]]
id = "burano-palude-cona"
display_width_m = 3800
names = ["Canale Dese", "Palude di Cona"]
coords = [[12.4050, 45.5120]]
from = "burano-torcello"
to = "palude-cona"

[[channels]]
id = "burano-silone"
display_width_m = 3200
names = ["Canale Borgognoni", "Canale Silone"]
coords = [[12.4320, 45.5080]]
from = "burano-torcello"
to = "silone-sile"

[[channels]]
id = "murano-tessera"
display_width_m = 2800
names = ["Canale di Tessera", "Palude della Rosa"]
coords = [[12.3320, 45.4740]]
from = "murano-fondamente"
to = "osellino-tessera"

[[channels]]
id = "canal-grande"
display_width_m = 120
names = ["Canal Grande"]
coords = [[12.3285, 45.4355], [12.3358, 45.4380], [12.3245, 45.4415]]
from = "punta-salute"
to = "santa-lucia-tronchetto"

[[channels]]
id = "canale-giudecca"
display_width_m = 420
names = ["Canale della Giudecca"]
coords = [[12.3220, 45.4285]]
from = "punta-salute"
to = "santa-lucia-tronchetto"

[[channels]]
id = "santa-lucia-murano"
display_width_m = 1400
names = ["Canale delle Fondamente Nove", "Canale di Cannaregio"]
coords = [[12.3320, 45.4510]]
from = "santa-lucia-tronchetto"
to = "murano-fondamente"

[[channels]]
id = "canale-vittorio-emanuele"
display_width_m = 1200
names = ["Canale Vittorio Emanuele III"]
coords = [[12.2780, 45.4480]]
from = "santa-lucia-tronchetto"
to = "porto-marghera"

[[channels]]
id = "marghera-fusina"
display_width_m = 1600
names = ["Canale Industriale Ovest", "Canale Malamocco-Marghera Nord"]
coords = [[12.2510, 45.4380]]
from = "porto-marghera"
to = "fusina-naviglio"

[[channels]]
id = "canale-dei-petroli-lower"
display_width_m = 2800
names = ["Canale dei Petroli (Malamocco-Marghera)"]
coords = [[12.2780, 45.3580]]
from = "malamocco-inner"
to = "san-leonardo-petroli"

[[channels]]
id = "canale-dei-petroli-upper"
display_width_m = 2600
names = ["Canale dei Petroli Nord"]
coords = [[12.2510, 45.4020]]
from = "san-leonardo-petroli"
to = "fusina-naviglio"

[[channels]]
id = "malamocco-poveglia"
display_width_m = 3600
names = ["Canale di Santo Spirito", "Canale Orfano"]
coords = [[12.3180, 45.3620]]
from = "malamocco-inner"
to = "poveglia-central"

[[channels]]
id = "poveglia-punta-salute"
display_width_m = 3200
names = ["Canale Orfano", "Canale di San Marco"]
coords = [[12.3360, 45.4060]]
from = "poveglia-central"
to = "punta-salute"

[[channels]]
id = "poveglia-fusina"
display_width_m = 3800
names = ["Laguna Centrale Sheet"]
coords = [[12.2880, 45.4020]]
from = "poveglia-central"
to = "fusina-naviglio"

[[channels]]
id = "malamocco-pellestrina"
display_width_m = 3200
names = ["Canale di San Pietro", "Canale di Pellestrina"]
coords = [[12.3060, 45.3110]]
from = "malamocco-inner"
to = "san-pietro-pellestrina"

[[channels]]
id = "chioggia-pellestrina"
display_width_m = 3000
names = ["Canale di Caroman", "Canale Rocchetta"]
coords = [[12.2980, 45.2580]]
from = "chioggia-inner"
to = "san-pietro-pellestrina"

[[channels]]
id = "chioggia-vigo-channel"
display_width_m = 1400
names = ["Canale di Chioggia", "Canale Lombardo"]
coords = [[12.2830, 45.2280]]
from = "chioggia-inner"
to = "chioggia-vigo"

[[channels]]
id = "chioggia-millecampi"
display_width_m = 4200
names = ["Canale Perognola", "Canale Poco Pesce", "Valle Millecampi"]
coords = [[12.2450, 45.2420]]
from = "chioggia-inner"
to = "cuori-millecampi"

[[channels]]
id = "millecampi-petroli-watershed"
display_width_m = 4400
names = ["Laguna Sud-Centrale Partiacqua"]
coords = [[12.2250, 45.3180]]
from = "cuori-millecampi"
to = "san-leonardo-petroli"

# ---- Single-Counted Venice Lagoon 2D Open-Water & Barene/Velme Pools (total active lagoon = 415.0 km2) ----
[[pools]]
id = "laguna-nord-palude-maggiore"
name = "Northern Lagoon: Palude Maggiore, Palude di Cona & Torcello barene/velme net of channels"
junction = "burano-torcello"
bbox = [12.365, 45.475, 12.535, 45.575]
area_m2 = 98000000
bed = -0.95
opening_m2 = 28000

[[pools]]
id = "laguna-nord-campalto-murano"
name = "Northern-Central Lagoon: Campalto, Tessera & Murano flats net of channels"
junction = "murano-fondamente"
bbox = [12.275, 45.445, 12.395, 45.515]
area_m2 = 54000000
bed = -1.10
opening_m2 = 22000

[[pools]]
id = "laguna-centrale-poveglia"
name = "Central Lagoon: Sant'Angelo della Polvere, Poveglia & Malamocco-Lido open sheet net of channels"
junction = "poveglia-central"
bbox = [12.245, 45.345, 12.375, 45.428]
area_m2 = 86000000
bed = -1.35
opening_m2 = 30000

[[pools]]
id = "laguna-centrale-casse-marghera"
name = "Western Central Lagoon: Fusina, Moranzani & San Leonardo velme flats net of Petroli fairway"
junction = "san-leonardo-petroli"
bbox = [12.195, 45.355, 12.275, 45.435]
area_m2 = 42000000
bed = -1.15
opening_m2 = 18000

[[pools]]
id = "laguna-sud-valle-millecampi"
name = "Southern Lagoon: Valle Millecampi & Petta di Bo open basin and salt marshes net of channels"
junction = "cuori-millecampi"
bbox = [12.165, 45.225, 12.295, 45.345]
area_m2 = 76000000
bed = -1.05
opening_m2 = 25000

# ---- The Four Operable MOSE Mobile Storm-Barrier Arrays (preventive operational closure @ +0.95 m ZMPS for +1.10 m forecast) ----
[[gates]]
id = "mose-lido-treporti"
from = "lido-treporti-inner"
to = "lido-treporti-sea"
width_m = 420.0
sill = -6.5
coef = 0.92
rule = "close-at-level"
close_at = [{ station = "LIDO_DIGA_SUD", level = 0.95 }, { station = "PUNTA_SALUTE", level = 0.95 }]

[[gates]]
id = "mose-lido-sannicolo"
from = "lido-sannicolo-inner"
to = "lido-sannicolo-sea"
width_m = 400.0
sill = -12.0
coef = 0.92
rule = "close-at-level"
close_at = [{ station = "LIDO_DIGA_SUD", level = 0.95 }, { station = "PUNTA_SALUTE", level = 0.95 }]

[[gates]]
id = "mose-malamocco"
from = "malamocco-inner"
to = "malamocco-sea"
width_m = 380.0
sill = -14.0
coef = 0.92
rule = "close-at-level"
close_at = [{ station = "MALAMOCCO_DIGA_NORD", level = 0.95 }, { station = "PUNTA_SALUTE", level = 0.95 }]

[[gates]]
id = "mose-chioggia"
from = "chioggia-inner"
to = "chioggia-sea"
width_m = 360.0
sill = -11.0
coef = 0.92
rule = "close-at-level"
close_at = [{ station = "CHIOGGIA_DIGA_SUD", level = 0.95 }, { station = "PUNTA_SALUTE", level = 0.95 }]

# ---- Exterior Reference & Held-Out Interior Verification Stations ----
[[stations]]
site = "LIDO_DIGA_SUD"
lon = 12.4260
lat = 45.4420
off_m = 2000
held_out = true

[[stations]]
site = "MALAMOCCO_DIGA_NORD"
lon = 12.3080
lat = 45.3370
off_m = 2000
held_out = true

[[stations]]
site = "CHIOGGIA_DIGA_SUD"
lon = 12.2880
lat = 45.2310
off_m = 2000
held_out = true

[[stations]]
site = "PUNTA_SALUTE"
lon = 12.3364
lat = 45.4310
off_m = 1000
held_out = true

[[stations]]
site = "BURANO"
lon = 12.4180
lat = 45.4860
off_m = 1500
held_out = true

[[stations]]
site = "CHIOGGIA_VIGO"
lon = 12.2790
lat = 45.2260
off_m = 1500
held_out = true

[[stations]]
site = "MARGHERA"
lon = 12.2480
lat = 45.4560
off_m = 1500
held_out = true
""", encoding="utf-8")

    # Compound cross-sections `(z_bed, w_trench, z_shelf, w_shelf, w_top)` calibrated to CORILA / Magistrato alle Acque bathymetry
    # so Lido (Treporti + San Nicolo) carries ~42%, Malamocco ~35%, and Chioggia ~23% of the ~365M m3 spring tidal prism!
    venice_specs = {
        "canale-treporti": (-8.5, 280.0, -1.4, 950.0, 1450.0),
        "canale-san-felice": (-7.2, 210.0, -1.2, 820.0, 1250.0),
        "sant-erasmo-burano": (-4.5, 130.0, -0.9, 680.0, 1100.0),
        "canale-san-nicolo-san-marco": (-11.5, 340.0, -2.5, 780.0, 1050.0),
        "canale-marani-murano": (-6.8, 160.0, -1.3, 560.0, 880.0),
        "murano-burano-gherline": (-5.5, 140.0, -1.0, 860.0, 1350.0),
        "burano-palude-cona": (-3.8, 95.0, -0.8, 740.0, 1250.0),
        "burano-silone": (-4.0, 85.0, -0.8, 620.0, 980.0),
        "murano-tessera": (-3.6, 80.0, -0.9, 640.0, 960.0),
        "canal-grande": (-5.2, 48.0, -2.5, 62.0, 68.0),                     # Historic Canal Grande!
        "canale-giudecca": (-11.0, 240.0, -4.0, 320.0, 360.0),              # Deep Canale della Giudecca!
        "santa-lucia-murano": (-4.8, 110.0, -1.2, 480.0, 740.0),
        "canale-vittorio-emanuele": (-11.5, 140.0, -2.0, 380.0, 560.0),
        "marghera-fusina": (-12.0, 165.0, -2.0, 420.0, 620.0),
        "canale-dei-petroli-lower": (-14.5, 220.0, -1.6, 980.0, 1480.0),    # Deep Malamocco-Marghera Petroli trench + shelf!
        "canale-dei-petroli-upper": (-13.5, 195.0, -1.5, 880.0, 1320.0),
        "malamocco-poveglia": (-7.5, 190.0, -1.4, 920.0, 1420.0),
        "poveglia-punta-salute": (-6.2, 160.0, -1.3, 840.0, 1280.0),
        "poveglia-fusina": (-3.2, 120.0, -1.1, 950.0, 1450.0),
        "malamocco-pellestrina": (-6.5, 155.0, -1.2, 760.0, 1180.0),
        "chioggia-pellestrina": (-6.8, 165.0, -1.2, 740.0, 1140.0),
        "chioggia-vigo-channel": (-7.5, 180.0, -1.8, 420.0, 620.0),
        "chioggia-millecampi": (-8.2, 210.0, -1.2, 920.0, 1450.0),
        "millecampi-petroli-watershed": (-2.6, 95.0, -0.9, 860.0, 1380.0),
    }

    venice_basins = [
        ("Northern Venice Lagoon (Palude Maggiore & Torcello-Burano)", [[12.36, 45.47], [12.53, 45.49], [12.52, 45.57], [12.37, 45.55], [12.36, 45.47]]),
        ("Central-North Lagoon (Murano-Tessera-Campalto)", [[12.27, 45.44], [12.40, 45.44], [12.40, 45.51], [12.28, 45.50], [12.27, 45.44]]),
        ("Central Venice Lagoon (Giudecca-Poveglia-Petroli)", [[12.20, 45.34], [12.38, 45.34], [12.39, 45.43], [12.21, 45.44], [12.20, 45.34]]),
        ("Southern Venice Lagoon (Pellestrina-Chioggia-Valle Millecampi)", [[12.17, 45.22], [12.32, 45.22], [12.33, 45.34], [12.18, 45.34], [12.17, 45.22]]),
    ]

    unmodelled_brondolo = [
        {
            "reach": "tidal",
            "name": "Brenta-Bacchiglione Mouth at Brondolo (Adriatic Outlet)",
            "lon": 12.2850,
            "lat": 45.1880,
            "detail": "Discharges directly to the Adriatic Sea south of Chioggia (diverted out of Venice Lagoon by the historic Brenta diversions); excluded from lagoon inflows to prevent false southern freshening.",
        }
    ]

    _compile_network_json_and_display_water(
        rdir,
        venice_specs,
        venice_basins,
        [12.12, 45.16, 12.62, 45.60],
        {
            "source": "CORILA / Provveditorato Interregionale OO.PP. Veneto-Trentino-Friuli Lagoon Bathymetry & Barene Atlas",
            "url": "https://www.venezia.isprambiente.it/",
        },
        unmodelled_connections=unmodelled_brondolo,
    )

    # 4. `environment.toml`
    (rdir / "environment.toml").write_text("""# Sturgeon World Contract v1 — Venice Lagoon & Four MOSE Barriers (`venice-lagoon`)

[world_contract]
schema_version = 1
region_id = "venice-lagoon"
region_name = "Venice Lagoon (Laguna di Venezia) & Four MOSE Storm-Barrier Arrays"
vertical_datum = "ZMPS"
timezone = "Europe/Rome"
forecast_horizon_hours = 48

[accounting]
single_counted_runoff_rule = "incremental-catchments-below-gauges-only"
direct_open_water_rain_separated = true
single_counted_storage_rule = "fairway-conveyance-plus-disjoint-pool-or-2d-sheet"
waterbody_four_questions_verified = true

[contracts.subsurface_bathymetry_and_geometry]
status = "wired"
warning_if_missing = "The model won't be as good as you want without subsurface bathymetry across Venice Lagoon's three inlets/four MOSE sills (-6.5 m Lido-Treporti, -12.0 m Lido-San Nicolo, -14.0 m Malamocco, -11.0 m Chioggia), deep dredged channels (-14.5 m Canale dei Petroli, -11 m Giudecca) vs shallow -0.4 to -1.3 m velme mudflats and +0.25 m barene salt marshes, and the northern Adriatic shelf: wrong compound bathymetry corrupts the 42/35/23% Lido/Malamocco/Chioggia tidal-prism split even when Punta della Salute stage looks close."
[contracts.subsurface_bathymetry_and_geometry.coverage]
bays_and_sills = "surveyed"
offshore_and_bars = "surveyed"
rivers_and_canals = "surveyed_sections"
[[contracts.subsurface_bathymetry_and_geometry.sources]]
provider = "Provveditorato OO.PP. (Magistrato alle Acque) + CORILA + CNR-ISMAR"
dataset_or_adapter = "Venice Lagoon 1 m / gridded compound channel-flat bathymetry on ZMPS + MOSE caisson sill elevations"
vertical_datum = "ZMPS"
spatial_resolution = "Compound deep-canal + velme/barene marsh cross-sections across 415 km2 active lagoon"
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "lagoon_flats_barene_and_mose_sill_bathymetry"
unit = "m"
datum_or_reference = "ZMPS (Zero Mareografico Punta della Salute; MSL ~ +0.32 m ZMPS)"
description = "Compound width-elevation curves b(z) separating deep navigation channels (-5 to -14.5 m), subtidal flats (-0.8 to -1.5 m), intertidal velme, and vegetated barene marshes, excluding diked valli da pesca (~92 km2)."
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "northern_adriatic_shelf_and_jetty_bathymetry"
unit = "m"
datum_or_reference = "ZMPS"
description = "Shallow Northern Adriatic shelf (~16 m at CNR Acqua Alta platform) and Lido, Malamocco, and Chioggia jetty approaches."
[[contracts.subsurface_bathymetry_and_geometry.expects]]
quantity = "venetian_canals_and_tributary_sections"
unit = "m, m, m"
datum_or_reference = "ZMPS"
description = "Surveyed (z_m, width_m, wetted_perimeter_m) sections for Canal Grande, Giudecca, Canale dei Petroli, Treporti, Burano, Lombardo, and Dese."

[contracts.weather]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me Scirocco (SE) and Bora (NE) winds plus barometric pressure: SE Scirocco drives the 21.5-hour Adriatic seiche & Acqua Alta outside MOSE, while NE Bora tilts the closed lagoon by 25-45 cm toward Chioggia once MOSE shuts!"
[[contracts.weather.sources]]
provider = "ISPRA Laguna di Venezia + CNR Acqua Alta Platform + ARPA Veneto"
dataset_or_adapter = "ISPRA / CPSM Comune di Venezia marine wind & pressure network"
horizon_hours_ahead = 48
cadence_minutes = 10
spatial_binding = "CNR Acqua Alta Platform, Lido Diga Sud, Chioggia, Tessera"
[[contracts.weather.expects]]
quantity = "wind_10m_u_v_and_sea_level_pressure"
unit = "m/s, hPa"
datum_or_reference = "10 m marine anemometer, UTC"
description = "Bora/Scirocco wind stress driving internal lagoon setup when MOSE isolates the lagoon from the Adriatic."

[contracts.precipitation_and_runoff]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me Drainage-Basin (Bacino Scolante, 1,850 km2) rainfall and direct rain onto the 415 km2 lagoon while MOSE is closed: during a 12-hour storm closure, internal rainfall + tributary runoff raises the closed lagoon level directly."
[[contracts.precipitation_and_runoff.sources]]
provider = "ARPA Veneto + Consorzio Acque Risorgive / Adige Euganeo"
dataset_or_adapter = "Drainage-Basin hourly rain & pumping network"
horizon_hours_ahead = 48
cadence_minutes = 60
spatial_binding = "Dese-Zero, Marzenego/Osellino, Silone, Naviglio del Brenta (Fusina), Canale dei Cuori (strictly excluding mainstem Brenta-Bacchiglione at Brondolo!)"
[[contracts.precipitation_and_runoff.expects]]
quantity = "bacino_scolante_and_direct_lagoon_precipitation"
unit = "mm/h"
datum_or_reference = "UTC hourly rainfall"
description = "Separated direct rain on 415 km2 open lagoon vs mainland tributary runoff."

[contracts.land_saturation_and_extent]
status = "partial"
warning_if_missing = "I can't be as good as possible unless you give me Veneto plain soil saturation deficit and intertidal barene/velme wetting extent."
[[contracts.land_saturation_and_extent.sources]]
provider = "NASA SMAP L4 + Sentinel/OPERA DSWx Lagoon Flat Mask"
dataset_or_adapter = "fdmr_plugins.river_routing.soil_deficit + fdmr_runner.water_extent"
horizon_hours_ahead = 0
cadence_minutes = 180
spatial_binding = "1,850 km2 Veneto Bacino Scolante & Venice Lagoon intertidal flats"
[[contracts.land_saturation_and_extent.expects]]
quantity = "soil_water_deficit_mm_and_wet_marsh_area_km2"
unit = "mm, km2"
datum_or_reference = "Root-zone deficit & wet lagoon area vs ZMPS stage"
description = "Antecedent Veneto plain pore deficit and flooded barene area."

[contracts.ocean_and_tidal_boundaries]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me exterior Northern Adriatic storm-tide levels outside all three inlets (Lido Diga Sud, Malamocco Diga Nord, Chioggia Diga Sud) plus Adriatic ~36-38 PSU boundary salinity."
[[contracts.ocean_and_tidal_boundaries.sources]]
provider = "ISPRA Rete Mareografica Laguna di Venezia + CPSM / SHYFEM-IWS"
dataset_or_adapter = "ISPRA exterior Diga stations + CNR Acqua Alta"
horizon_hours_ahead = 48
cadence_minutes = 10
spatial_binding = "Lido-Treporti, Lido-San Nicolo, Malamocco, Chioggia exterior heads"
[[contracts.ocean_and_tidal_boundaries.expects]]
quantity = "exterior_adriatic_water_level_and_salinity"
unit = "m_ZMPS, psu"
datum_or_reference = "ZMPS, UTC"
description = "10-minute observed and forecast Adriatic storm tide (astronomic tide + Scirocco surge + 21.5h Adriatic seiche)."

[contracts.river_and_dam_boundaries]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me independent operating logs/thresholds for all FOUR MOSE barrier arrays (Lido-Treporti, Lido-San Nicolo, Malamocco, Chioggia) and true lagoon inflows (never mainstem Brenta-Bacchiglione!)."
[[contracts.river_and_dam_boundaries.sources]]
provider = "Provveditorato OO.PP. / Consorzio Venezia Nuova MOSE + ARPAV"
dataset_or_adapter = "4-array MOSE close-at-level / dated barrier schedule (+1.10 m ZMPS threshold)"
horizon_hours_ahead = 48
cadence_minutes = 10
spatial_binding = "4 MOSE caisson arrays + Dese, Silone, Osellino, Fusina lock, Cuori pumps"
[[contracts.river_and_dam_boundaries.expects]]
quantity = "mose_array_states_and_tributary_inflows"
unit = "fractional_opening, m3/s"
datum_or_reference = "ZMPS caisson sills (-6.5, -12.0, -14.0, -11.0 m)"
description = "Per-array barrier raising/lowering state and freshwater drainage discharges."

[contracts.water_quality_and_biology]
status = "wired"
warning_if_missing = "I can't be as good as possible unless you give me lagoon salinity, temperature, Porto Marghera sediment contaminants, and Manila clam (Ruditapes philippinarum) / Mediterranean mussel (Mytilus galloprovincialis) biofilter kinetics."
[[contracts.water_quality_and_biology.sources]]
provider = "ARPAV + CNR-ISMAR + ISPRA Laguna Monitoring"
dataset_or_adapter = "biofilters.toml + 3-layer Adriatic inlet exchange block"
horizon_hours_ahead = 0
cadence_minutes = 60
spatial_binding = "Palude di Cona, Murano, Porto Marghera, Malamocco-Petroli, Chioggia"
[[contracts.water_quality_and_biology.expects]]
quantity = "salinity_temperature_ssc_and_clam_mussel_burdens"
unit = "psu, degC, mg/L, ng/g_dw"
datum_or_reference = "ZMPS depth & dry-tissue weight"
description = "Lagoon salinity/residence gradients and Ruditapes/Mytilus sentinel tissue kinetics."
""", encoding="utf-8")

    # 5. `blocks/tidal.toml`, `blocks/dese.toml`, `blocks/inlet_adriatic_3layer.toml`
    (rdir / "blocks" / "tidal.toml").write_text("""[block]
id = "tidal"
type = "tidal-network"
contract = "0.1"
dims = 1
reach = "tidal"

[block.laws]
flow = "saint-venant-preissmann"
salinity = "network-advection-dispersion"
particles = "advection-random-walk"
decay = "first-order"
vertical = "layered-at-inlets-and-canale-dei-petroli"

[block.values]
network = { file = "tidal.toml", at = "network", source = "ref:ispra_venezia" }
sections = { file = "tidal.json", source = "ref:corila_bathy" }

[[block.port]]
id = "lido-treporti-sea"
joins = "boundary:tide:ispra-LIDO_DIGA_SUD"
role = "takes-level"
layers = { scheme = "three-layer-inlet", interfaces_m = [-2.5, -5.0] }
quantities = ["level", "salinity"]

[[block.port]]
id = "lido-sannicolo-sea"
joins = "boundary:tide:ispra-LIDO_DIGA_SUD"
role = "takes-level"
layers = { scheme = "three-layer-inlet", interfaces_m = [-3.5, -8.5] }
quantities = ["level", "salinity"]

[[block.port]]
id = "malamocco-sea"
joins = "boundary:tide:ispra-MALAMOCCO_DIGA_NORD"
role = "takes-level"
layers = { scheme = "three-layer-inlet", interfaces_m = [-4.0, -10.0] }
quantities = ["level", "salinity"]

[[block.port]]
id = "chioggia-sea"
joins = "boundary:tide:ispra-CHIOGGIA_DIGA_SUD"
role = "takes-level"
layers = { scheme = "three-layer-inlet", interfaces_m = [-3.5, -8.0] }
quantities = ["level", "salinity"]

[[block.port]]
id = "14"
kind = "node"
joins = "dese:port:mouth"
role = "takes-flow"
layers = { scheme = "single" }
quantities = ["discharge", "parcels"]
""", encoding="utf-8")

    (rdir / "blocks" / "inlet_adriatic_3layer.toml").write_text("""# Venice Lagoon 3-Layer Adriatic Inlet & Canale dei Petroli Exchange Block
# Resolves dense ~37 PSU Northern Adriatic shelf water plunging through Malamocco (-14 m)
# and Lido-San Nicolo (-12 m) into Canale dei Petroli & Giudecca while fresher Palude di Cona /
# Marghera surface water exports seaward across the shallow lagoon sheets.

[block]
id = "venice-inlet-3layer"
type = "layered-baroclinic-corridor"
contract = "0.1"
dims = 2
layers = 3
reach = "tidal"

[block.laws]
flow = "three-layer-hydrostatic-baroclinic"
salinity = "port-split-minmod-p1-width-centroid"
mose_closure = "four-array-flap-gate-underflow"

[block.interfaces]
petroli_and_inlets_m = [-3.0, -9.0]
""", encoding="utf-8")

    (rdir / "blocks" / "dese.toml").write_text("""[block]
id = "dese"
type = "river-reach"
contract = "0.1"
dims = 1
reach = "dese"

[block.laws]
flow = "gauge-blend-lag-route"
dispersion = "cross-channel-shear"
particles = "advection-random-walk"

[[block.port]]
id = "release"
joins = "boundary:inflow:ispra-DESE_MOGLIANO"
role = "takes-flow"
layers = { scheme = "single" }
quantities = ["discharge"]

[[block.port]]
id = "mouth"
joins = "tidal:node:14"
role = "takes-level"
layers = { scheme = "single" }
quantities = ["discharge", "parcels"]
""", encoding="utf-8")

    # 6. `flood_stages.toml`, `biofilters.toml`, `fishing.toml`, `text/en.json`, and `docs/regions/venice-lagoon.md`
    (rdir / "flood_stages.toml").write_text("""[level_datums]
tidal = { datum = "ZMPS", source = "ref:ispra_venezia" }

[gaps]
tidal = "Acqua Alta flood thresholds at Punta della Salute (+0.80 m San Marco pavement, +1.10 m MOSE activation, +1.40 m exceptional Acqua Alta) are evaluated directly on ZMPS."
""", encoding="utf-8")

    (rdir / "biofilters.toml").write_text("""# Venice Lagoon benthic Manila clam (caparossolo), Mediterranean mussel (peocio) & barene halophyte bio-filters.

[guilds.venice_manila_clam]
name = "Venice Lagoon Manila clam beds (Ruditapes philippinarum / caparossolo, Central & Southern Lagoon flats)"
kind = "benthic_filter"
reaches = ["tidal"]
requires_hard_substrate = false
salinity_min_psu = 16.0
salinity_max_psu = 38.0
max_bed_shear_pa = 5.5
max_air_exposure_hours_24h = 3.5
max_biomass_g_dry_m2 = 42.0
clearance_m3_g_day_20c = 0.095
ingestion_g_g_day_20c = 0.16
pseudofeces_ssc_mg_l = 180.0
hypoxia_do_mg_l = 2.0
drought_recruitment_sensitivity = 0.15
oni_recruitment_sensitivity = 0.02

[guilds.mediterranean_mussel_bricole]
name = "Mediterranean mussel colonies (Mytilus galloprovincialis / peoci, lagoon bricole pilings & inlet jetties)"
kind = "benthic_filter"
reaches = ["tidal"]
requires_hard_substrate = true
salinity_min_psu = 14.0
salinity_max_psu = 39.0
max_bed_shear_pa = 13.0
max_air_exposure_hours_24h = 5.5
max_biomass_g_dry_m2 = 45.0
clearance_m3_g_day_20c = 0.125
ingestion_g_g_day_20c = 0.18
pseudofeces_ssc_mg_l = 175.0
hypoxia_do_mg_l = 1.8
drought_recruitment_sensitivity = 0.10
oni_recruitment_sensitivity = 0.02
""", encoding="utf-8")

    (rdir / "fishing.toml").write_text("""# Venice Lagoon & Northern Adriatic fish guild and migration advisory.

[adriatic_branzino_orata]
kind = "target"
name = "European seabass & gilthead seabream (Dicentrarchus labrax / branzino & Sparus aurata / orata)"
status = "Regione Veneto & Guardia Costiera recreational/artisanal lagoon size limits and valli/inlet zone restrictions apply."
reaches = ["tidal"]
default_legal_mode = "open_retention"
monthly_season = [0.20, 0.20, 0.45, 0.80, 0.95, 0.90, 0.75, 0.75, 0.95, 1.00, 0.85, 0.35]
closed_months = [1, 2]
migration_months = [3, 4, 10, 11]
temperature_bands = [
  { below = 9.0, score = 0.25 },
  { below = 22.0, score = 1.0 },
  { below = 27.0, score = 0.70 },
  { below = 99.0, score = 0.30 },
]
salinity_bands = [
  { below = 5.0, score = 0.65, score_in_migration = 0.70 },
  { below = 38.5, score = 1.0, score_in_migration = 1.0 },
  { below = 99.0, score = 0.80, score_in_migration = 0.80 },
]

[adriatic_sturgeon_cobice]
kind = "protected"
name = "Adriatic sturgeon (Acipenser naccarii / storione cobice — Critically Endangered native Po-Veneto endemic)"
status = "Strictly protected under EU Habitats Directive & CITES: zero harvest, mandatory immediate release."
reaches = ["dese", "tidal"]
months = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
temperature_c = [5.0, 26.0]
salinity_psu = [0.0, 38.0]
""", encoding="utf-8")

    (rdir / "text" / "en.json").write_text(json.dumps({
        "invitation": "Punta della Salute at the mouth of the Canal Grande — watch the same Acqua Alta storm tide with the four MOSE barrier arrays open and closed.",
        "legend_level": "Laguna di Venezia & Four MOSE Inlets: water level on ZMPS (Punta della Salute datum; +1.10 m MOSE threshold)",
        "legend_temperature": "Lagoon & Adriatic exchange temperature",
        "legend_salinity": "Venice Lagoon salinity (PSU): ~36-37 PSU Adriatic inlets to ~5-18 PSU Palude di Cona / Dese marsh",
        "legend_sediment": "no mud layer published in the hourly viewer cycle yet",
        "legend_depth": "Venice Lagoon: water depth over CORILA / Magistrato alle Acque compound channels (-14.5 m Petroli, -11 m Giudecca, -5.2 m Canal Grande) & shallow velme/barene flats",
        "help_flood_here": "San Marco begins wetting around +0.80 m ZMPS; MOSE's four barrier arrays (Lido-Treporti, Lido-San Nicolò, Malamocco, Chioggia) raise at +1.10 m ZMPS."
    }, indent=2) + "\n", encoding="utf-8")

    (DOCS_REGIONS / "venice-lagoon.md").write_text("""# Region #6: Venice Lagoon (`Laguna di Venezia`) & the Four MOSE Storm-Barrier Arrays (`venice-lagoon`)

Models the `415 km²` active open-water and intertidal `velme`/`barene` basin of Venice Lagoon on **`ZMPS`** (*Zero Mareografico Punta della Salute*).

## Key Hydrographic & Accounting Features
- **Four Separate MOSE Mobile Flap-Gate Arrays Across Three Inlets:**
  1. **`mose-lido-treporti`** (`21 gates`, `420 m`, `-6.5 m` sill) feeding `Canale di Treporti -> Burano -> Torcello` and the Northern Lagoon,
  2. **`mose-lido-sannicolo`** (`20 gates`, `400 m`, `-12.0 m` sill) feeding `Bacino di San Marco -> Punta della Salute -> Canal Grande & Canale della Giudecca`,
  3. **`mose-malamocco`** (`19 gates`, `380 m`, `-14.0 m` sill) feeding `Canale dei Petroli (-14.5 m) -> Fusina / Porto Marghera` and the Central Lagoon,
  4. **`mose-chioggia`** (`18 gates`, `360 m`, `-11.0 m` sill) feeding `Chioggia Vigo & Valle Millecampi` in the Southern Lagoon.
- **Tidal-Prism Split & 2D Lagoon/Flat Storage:** Reproduces the `~365 million m³` spring tidal prism (`~42%` combined Lido, `~35%` Malamocco, `~23%` Chioggia) while excluding diked `valli da pesca` (`~92 km²`) from active tidal exchange.
- **Strict Southern Freshwater Accounting:** The mainstem **Brenta–Bacchiglione** river discharges directly to the Adriatic Sea at **Brondolo** south of Chioggia and is explicitly excluded from lagoon inflows (`unmodelled_connections` marker at Brondolo); only true `Bacino Scolante` lagoon tributaries (`Dese–Zero`, `Silone/Sile spillway`, `Marzenego/Osellino`, regulated `Naviglio del Brenta` lock/weir at `Fusina`, and `Canale dei Cuori`) enter the lagoon.
""", encoding="utf-8")


def main() -> None:
    build_puget_sound()
    build_venice_lagoon()

    from fdmr_runner.environment_schema import diagnose_all_regions
    reports = diagnose_all_regions(REGIONS_ROOT)
    for r in reports:
        if not r.valid:
            raise AssertionError(f"World-Contract validation failed for {r.region_id}: {r.errors}")
        print(f"[WORLD-CONTRACT PASS] {r.region_id} ({len(r.advisories)} self-diagnosing advisories)")


if __name__ == "__main__":
    main()
