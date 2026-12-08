"""Draw docs/data-flow.svg: the block diagram of how data flows, from the
agencies' services to a visitor's screen, each box naming its code.

The picture is written here as data (boxes, their words, the arrows between
them), so a change to the pipeline is a change to this file, then:

  python tools/data_flow.py          write docs/data-flow.svg
  python tools/data_flow.py --check  fail if docs/data-flow.svg is out of date

The colours are the app's palette (ui/public/palette.css), by their names.
"""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "data-flow.svg"

# The palette (ui/public/palette.css).
OBSIDIAN = "#10171A"
POLAR = "#F2F6F8"
DOLPHIN_300 = "#B4BEC4"
DOLPHIN_500 = "#525D64"
DOLPHIN_600 = "#354047"
RETICLE = "#97C798"
PHOSPHOR = "#569E56"
OSCILLOSCOPE = "#3B783D"
CATHODE_FOREST = "#244D26"
CADMIUM_LIGHT = "#FA742A"
TEAL = "#84BEC4"

W, H = 1800, 1200
SANS = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"
MONO = "Consolas, 'SFMono-Regular', ui-monospace, monospace"

out: list[str] = []


def text(x, y, s, size=12, fill=POLAR, weight="normal", anchor="start", mono=False, italic=False):
    style = ' font-style="italic"' if italic else ""
    out.append(
        f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}"{style}>{escape(s)}</text>'
    )


def lines(x, y, rows, gap=16):
    """rows: (words, kind) with kind "body", "muted" or "code"; returns the y after."""
    for s, kind in rows:
        if kind == "code":
            text(x, y, s, 11, TEAL, mono=True)
        elif kind == "muted":
            text(x, y, s, 11.5, DOLPHIN_300)
        else:
            text(x, y, s, 12)
        y += gap
    return y


def box(x, y, w, h, title, rows=(), stroke=DOLPHIN_500, fill=DOLPHIN_600, title_fill=POLAR, dash=None, rx=8, tag=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{d}/>')
    if tag:
        tw = 9 + 6.6 * len(tag)
        out.append(f'<rect x="{x + w - tw - 8}" y="{y + 8}" width="{tw}" height="17" rx="8.5" fill="{OBSIDIAN}" stroke="{stroke}"/>')
        text(x + w - 8 - tw / 2, y + 20.5, tag, 10.5, stroke if stroke != DOLPHIN_500 else DOLPHIN_300, anchor="middle")
    if title:
        text(x + 12, y + 22, title, 13.5, title_fill, "bold")
    lines(x + 12, y + 41, rows)


def cylinder(x, y, w, h, title, rows=(), stroke=TEAL):
    e = 9
    out.append(
        f'<path d="M{x},{y + e} a{w / 2},{e} 0 0,0 {w},0 a{w / 2},{e} 0 0,0 {-w},0 v{h - 2 * e} '
        f'a{w / 2},{e} 0 0,0 {w},0 v{-(h - 2 * e)}" fill="{DOLPHIN_600}" stroke="{stroke}" stroke-width="1.5"/>'
    )
    text(x + 12, y + 2 * e + 20, title, 13.5, POLAR, "bold")
    lines(x + 12, y + 2 * e + 39, rows)


def arrow(points, colour=DOLPHIN_300, dash=None, label=None, at=None, anchor="middle", marker="a"):
    d = " ".join(("M" if i == 0 else "L") + f"{px},{py}" for i, (px, py) in enumerate(points))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="1.6"{da} marker-end="url(#{marker})"/>')
    if label:
        lx, ly = at
        for i, s in enumerate(label.split("\n")):
            text(lx, ly + i * 14, s, 11, colour if colour != DOLPHIN_300 else DOLPHIN_300, anchor=anchor, italic=True)


def column_head(x, w, n, title, sub):
    out.append(f'<circle cx="{x + 13}" cy="96" r="12" fill="{OSCILLOSCOPE}"/>')
    text(x + 13, 100.5, str(n), 12.5, POLAR, "bold", "middle")
    text(x + 33, 101, title, 15, RETICLE, "bold")
    text(x + 33, 118, sub, 11.5, DOLPHIN_300)


def draw() -> str:
    out.clear()
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
               f'aria-label="Sturgeon: how data flows from public data services, through the model runner, to a visitor\'s screen">')
    out.append("<defs>")
    for mid, colour in (("a", DOLPHIN_300), ("o", CADMIUM_LIGHT), ("g", RETICLE), ("t", TEAL)):
        out.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                   f'<path d="M0,0 L10,5 L0,10 z" fill="{colour}"/></marker>')
    out.append("</defs>")
    out.append(f'<rect width="{W}" height="{H}" fill="{OBSIDIAN}"/>')

    text(30, 42, "Sturgeon: how the data flows", 24, POLAR, "bold")
    text(30, 66, "From the agencies' services to a visitor's screen. Each box names the code that does it. "
         "Nothing reaches the screen that the model runner has not published, and the screen computes nothing about the water.", 13, DOLPHIN_300)

    # --- 1. Sources -----------------------------------------------------------------------------
    column_head(30, 270, 1, "Public data services", "references.md, kind data")
    src = [
        ("Gauges and stations", ["USGS, CDEC, NOAA CO-OPS,", "NDBC, Rijkswaterstaat"]),
        ("Forecasts", ["CNRFC rivers, NWS weather and rain,", "NWM, NOAA SFBOFS and WCOFS"]),
        ("Operations", ["USACE flood control, USBR CVO,", "DWR's reports (via CDEC)"]),
        ("Satellites", ["ECOSTRESS, SMAP, OPERA, SNODAS,", "OpenET, SWOT, HF radar"]),
        ("Ocean and land", ["CPC ENSO, CoastWatch, WW3 waves,", "USGS 3DEP, NHDPlus, OSM, PDOK"]),
        ("Flood stages", ["NWS NWPS, NOAA flood levels and", "high-tide flooding thresholds"]),
    ]
    y = 140
    for title, rows in src:
        box(30, y, 270, 78, title, [(r, "body") for r in rows])
        arrow([(300, y + 39), (348, y + 39)])
        y += 88

    # Region packages (data only).
    box(30, 690, 270, 200, "Region packages", [
        ("regions/<id>/", "code"),
        ("TOML and JSON, data only:", "body"),
        ("reaches, stations, rules, gates,", "body"),
        ("flood stages, every number with", "body"),
        ("its source (ref:<key>)", "body"),
        ("sf-bay-delta, rhine-meuse, columbia,", "muted"),
        ("test-colorado (tests only)", "muted"),
    ], stroke=RETICLE, tag="data")

    # --- 2. Gather -----------------------------------------------------------------------------
    column_head(350, 250, 2, "Gather", "fetch, every cycle")
    box(350, 140, 250, 518, "Adapters", [
        ("python/fdmr_adapters", "code"),
        ("One per service. Each turns", "body"),
        ("what it reads into SI units", "body"),
        ("and names its source.", "body"),
        ("", "body"),
        ("usgs  cdec  cdec_reports", "code"),
        ("noaa_tides  ndbc  rws", "code"),
        ("cnrfc  noaa_weather", "code"),
        ("nws_precip  noaa_ofs", "code"),
        ("usace_spk  usbr_cvo", "code"),
        ("ecostress  smap  opera", "code"),
        ("snodas  openet  swot", "code"),
        ("hfradar  cpc  erddap", "code"),
        ("usgs3dep  nhdplus  osm", "code"),
        ("pdok  nwps  ncat  ww3", "code"),
        ("", "body"),
        ("run by fdmr_runner.fetch: a", "muted"),
        ("failed fetch is named, the", "muted"),
        ("rest carry on", "muted"),
    ])
    arrow([(475, 658), (475, 698)])
    cylinder(350, 700, 250, 150, "Local store", [
        ("python/fdmr_store", "code"),
        ("store/fdmr.sqlite", "code"),
        ("every value, its time", "body"),
        ("and its source", "body"),
    ])

    # --- 3. Model runner -------------------------------------------------------------------------
    column_head(650, 500, 3, "Model runner", "CT 705, runner/schedule/cycle.sh: hourly, every 6 hours, nightly")
    out.append(f'<rect x="650" y="132" width="500" height="900" rx="12" fill="none" stroke="{PHOSPHOR}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    arrow([(600, 775), (648, 775)])
    text(625, 766, "inputs", 10.5, DOLPHIN_300, anchor="middle", italic=True)
    arrow([(300, 790), (325, 790), (325, 880), (648, 880)], RETICLE, marker="g")
    text(475, 872, "how each reach is set up", 11, RETICLE, anchor="middle", italic=True)

    bx, bw = 675, 262
    box(bx, 150, bw, 104, "Rivers", [
        ("fdmr_plugins.river_routing", "code"),
        ("each river from its dam: travel", "body"),
        ("times, heat budget; recalibrated", "body"),
        ("nightly; virtual gauges (#116)", "muted"),
    ], tag="hourly")
    box(bx, 266, bw, 120, "Delta: DSM2", [
        ("fdmr_runner.delta, plugins.dsm2", "code"),
        ("DWR's HYDRO: flows and levels", "body"),
        ("QUAL: salinity, temperature", "body"),
        ("GTM: suspended sediment", "body"),
        ("DWR's study, live inputs", "muted"),
    ], tag="6-hourly")
    box(bx, 400, bw, 136, "Our solver", [
        ("fdmr_runner.shadow, network_run", "code"),
        ("Saint-Venant in fdmr-math. Delta:", "body"),
        ("beside HYDRO, DWR's gates and 87", "body"),
        ("rules, compared, not published", "body"),
        ("Rhine-Meuse & Columbia networks:", "body"),
        ("published hourly (#152, #194)", "muted"),
    ], stroke=CADMIUM_LIGHT, title_fill=CADMIUM_LIGHT, tag="shadow, live")
    arrow([(bx + 60, 386), (bx + 60, 400)], CADMIUM_LIGHT, marker="o")
    text(bx + 70, 396, "same inputs; HYDRO's results to compare", 10.5, CADMIUM_LIGHT, italic=True)
    box(bx, 550, bw, 74, "Export canals", [
        ("fdmr_runner.canals", "code"),
        ("the pumps' canals, from the Delta", "body"),
    ], tag="6-hourly")
    box(bx, 638, bw, 120, "Bay and coast: NOAA", [
        ("fdmr_runner.bay, fdmr_runner.coast", "code"),
        ("SFBOFS, its net flow the Delta's;", "body"),
        ("WCOFS past it, mesh to mesh (#113);", "body"),
        ("depth layers, surface and bed views", "body"),
        ("checked against HF radar, buoys", "muted"),
    ], tag="6-hourly")
    box(bx, 772, bw, 100, "Flood stages", [
        ("fdmr_runner.flood", "code"),
        ("each stretch against its gauge's", "body"),
        ("stages; the land lower than the", "body"),
        ("water (USGS 3DEP) (#48)", "body"),
    ])

    # Publish: every block joins here.
    px, pw = 965, 162
    box(px, 150, pw, 722, "Publish", [
        ("fdmr_runner.publish", "code"),
        ("joins every reach", "body"),
        ("at its hand-offs", "body"),
        ("", "body"),
        ("writes, for each", "body"),
        ("reach, what it", "body"),
        ("assumed and the", "body"),
        ("maths it ran", "body"),
        ("", "body"),
        ("fdmr_plugins.biology:", "code"),
        ("habitat, blooms,", "body"),
        ("BioSideCar", "body"),
        ("", "body"),
        ("files through", "body"),
        ("crates/fdmr-format", "code"),
        ("(.fdf, version 1.3)", "muted"),
    ], fill=CATHODE_FOREST, stroke=PHOSPHOR)
    for cy in (202, 326, 468, 587, 698, 822):
        arrow([(bx + bw, cy), (px - 2, cy)], CADMIUM_LIGHT if cy == 468 else DOLPHIN_300, marker="o" if cy == 468 else "a")

    # The math library.
    box(675, 890, 452, 124, "Math library: fdmr-math (Rust)", [
        ("crates/fdmr-math, called from Python through crates/fdmr-py", "code"),
        ("Pure calculation, nothing about any place: wave routing,", "body"),
        ("Saint-Venant, shallow 2-D, dispersion, waves, sediment, ice, biology.", "body"),
        ("The same code runs in the viewer, as WebAssembly.", "muted"),
    ], stroke=RETICLE, title_fill=RETICLE)

    # --- 4. Published ----------------------------------------------------------------------------
    column_head(1185, 265, 4, "Published", "/srv/fdmr-data/publish")
    cylinder(1185, 140, 265, 432, "Published cycle", [
        ("publish/<region>/<cycle>", "code"),
        ("current points at the newest", "muted"),
        ("", "body"),
        ("index.json", "code"),
        ("  reaches, assumptions, maths", "body"),
        ("geometry/", "code"),
        ("<reach>/<day>.fdf", "code"),
        ("  flows, levels, quality", "body"),
        ("bay/<day>.layers.fdf", "code"),
        ("  surface, middle, bed thirds", "body"),
        ("bay/<day>.views.fdf, .wind.fdf", "code"),
        ("  currents at the surface, the bed", "body"),
        ("bay/exchange.json (nightly)", "code"),
        ("overlays.json", "code"),
        ("  stations, satellites, dams", "body"),
        ("flood.json, flood_land.json", "code"),
        ("shadow.json", "code"),
        ("skill.json", "code"),
        ("fishing.json, blooms.json", "code"),
    ])
    arrow([(1127, 300), (1183, 300)])
    cylinder(1185, 628, 265, 130, "Prediction ledger", [
        ("store/ledger/<region>.sqlite", "code"),
        ("every prediction kept, scored", "body"),
        ("against measurements as they come", "body"),
    ])
    arrow([(1127, 700), (1183, 700)])
    text(1156, 690, "predictions", 10.5, DOLPHIN_300, anchor="middle", italic=True)
    arrow([(1127, 862), (1183, 862)])
    box(1185, 808, 265, 110, "Nightly hindcast", [
        ("fdmr_runner.nightly", "code"),
        ("rerun as of 5 days ago with what", "body"),
        ("was known then; scored against", "body"),
        ("persistence; validation/*.json", "body"),
    ], tag="nightly")
    arrow([(1318, 808), (1318, 762)])
    arrow([(1420, 628), (1420, 576)], label="scores", at=(1412, 606), anchor="end")

    # --- 5. Seen ---------------------------------------------------------------------------------
    column_head(1500, 275, 5, "Seen", "tripofisch.com/sturgeon/")
    box(1500, 140, 275, 80, "Caddy on CT 705, port 8091", [
        ("runner/web, deploy_app.sh", "code"),
        ("the viewer, the files, what-ifs", "body"),
    ])
    arrow([(1450, 180), (1498, 180)])
    box(1500, 246, 275, 70, "Web edge, CT 703", [
        ("routes /sturgeon/<region>/ only", "body"),
    ])
    arrow([(1637, 220), (1637, 244)])
    out.append(f'<rect x="1500" y="342" width="275" height="660" rx="12" fill="none" stroke="{DOLPHIN_500}" stroke-width="1.5"/>')
    text(1514, 366, "A visitor's browser", 13.5, DOLPHIN_300, "bold")
    arrow([(1637, 316), (1637, 340)])
    box(1514, 382, 247, 132, "Compute: a web worker", [
        ("ui/src/compute", "code"),
        ("crates/fdmr-wasm (fdmr-compute)", "code"),
        ("moves particles and pollutants", "body"),
        ("on the published flows; reads", "body"),
        ("the .fdf files", "body"),
    ])
    arrow([(1637, 514), (1637, 538)], label="positions and colours only", at=(1647, 530), anchor="start")
    box(1514, 540, 247, 132, "The map: display only", [
        ("ui/src/ui (Svelte, MapLibre)", "code"),
        ("particles, colour by speed, salt,", "body"),
        ("temperature, mud, level, depth;", "body"),
        ("flood stages; the Bay at a depth;", "body"),
        ("seabed and charts (#107, #108)", "body"),
        ("the 14 days before and after now", "muted"),
    ])
    box(1514, 690, 247, 172, "Reading pages", [
        ("ui/public, validation, editor", "code"),
        ("check: each cycle's checks and", "body"),
        ("  the shadow beside HYDRO", "body"),
        ("validation: each forecast scored", "body"),
        ("editor: the model, what-ifs (#131)", "body"),
        ("assumptions, experiments, nightly,", "body"),
        ("blocks, references, the sturgeon", "body"),
        ("forecast, blooms", "body"),
    ])
    box(1514, 880, 247, 106, "A person reads them", [
        ("Nothing tunes itself. A change is", "body"),
        ("made by hand: named, sourced, in", "body"),
        ("the code and its history.", "body"),
    ], stroke=CADMIUM_LIGHT, title_fill=CADMIUM_LIGHT)
    arrow([(1637, 862), (1637, 878)])
    arrow([(1637, 986), (1637, 1100), (165, 1100), (165, 892)], CADMIUM_LIGHT, dash="7 5", marker="o")
    text(900, 1093, "a change, by hand, to the code or a region package", 11, CADMIUM_LIGHT, anchor="middle", italic=True)

    # --- Legend ----------------------------------------------------------------------------------
    ly = 1150
    out.append(f'<line x1="30" y1="{ly - 22}" x2="{W - 30}" y2="{ly - 22}" stroke="{DOLPHIN_600}"/>')
    lx = 30
    for colour, dash, words in ((DOLPHIN_300, None, "data"),(RETICLE, None, "set-up (data only)"),
                                (CADMIUM_LIGHT, None, "our own solver"), (CADMIUM_LIGHT, "7 5", "a change by hand")):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 34}" y2="{ly}" stroke="{colour}" stroke-width="2"{da}/>')
        text(lx + 42, ly + 4, words, 12, DOLPHIN_300)
        lx += 60 + 7 * len(words)
    out.append(f'<path d="M{lx},{ly - 8} a12,4 0 0,0 24,0 a12,4 0 0,0 -24,0 v14 a12,4 0 0,0 24,0 v-14" fill="none" stroke="{TEAL}" stroke-width="1.5"/>')
    text(lx + 32, ly + 4, "kept on disk", 12, DOLPHIN_300)
    text(W - 30, ly + 4, "One host, webserver: CT 705 runs the model and serves it; CT 703 only routes. Generated by tools/data_flow.py.",
         11.5, DOLPHIN_500, anchor="end")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    svg = draw()
    if "--check" in sys.argv[1:]:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != svg:
            print("docs/data-flow.svg is out of date: run python tools/data_flow.py")
            return 1
        return 0
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
