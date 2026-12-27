"""Frozen test arms. See regional.md and follow-up.md."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARMS = ("marsh", "west", "both", "inland", "branches", "confluence", "shoal", "slough", "banks", "edge")
TIDAL = [461, 462, 463, 528, 489, 490]
SHOAL = [448, 449, 451, 572, 573]


def settings():
    """Only the additions to the three original gauges, in application order."""
    regional = json.loads((ROOT / "regional.md").read_text(encoding="utf-8").split("```json")[1].split("```")[0])
    west = regional[:2]
    limit = [dict(g, length_m=3000, channels=[c for c in g["channels"] if c not in (53, 436)]) for g in west]
    main = [dict(g, length_m=10000, channels=g["channels"]+extra)
            for g, extra in zip(regional[2:5], [[49], [48, 83], [46, 47]], strict=True)]
    main += regional[5:]
    main.append(dict(site="MSD", source="cdec", channel=6, length_m=10000, channels=list(range(1, 11))))
    msl = dict(site="MSL", source="cdec", channel=512, length_m=10000, channels=[511, 512, 513])
    banks = [dict(limit[0], channels=[50, 51, 52]), dict(limit[1], channels=[432, 433, 494, 495])]
    return dict(edge=banks+main, banks=banks+main, marsh=[], west=regional, both=regional, inland=regional[2:], branches=main,
                confluence=limit+main, shoal=limit+main, slough=west+main+[msl])
