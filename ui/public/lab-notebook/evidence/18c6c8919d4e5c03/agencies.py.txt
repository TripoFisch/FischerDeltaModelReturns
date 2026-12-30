"""Discover only public district and levee references. No restricted services."""

from pathlib import Path
import sys, json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(sys.argv[1])
assert ROOT.is_dir() and not ROOT.resolve().is_relative_to(
    Path(__file__).resolve().parents[3]
)
search = "https://www.arcgis.com/sharing/rest/search?"


def get(url, dest, cap=3_000_000):
    p = ROOT / dest
    if not p.exists():
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon field research"}), timeout=14
        ) as f:
            raw = f.read(cap)
        assert len(raw) < cap
        data = json.loads(raw)
        assert "error" not in data
        with p.open("xb") as f:
            f.write(raw)
    return json.loads(p.read_bytes())


if __name__ == "__main__":
    for i, q in enumerate(
        [
            "Reclamation Districts California",
            "Delta Levees DWR",
            "San Joaquin reclamation district",
        ]
    ):
        try:
            raw = get(
                search
                + urlencode(
                    {"q": q + ' type:"Feature Service"', "num": 50, "f": "json"}
                ),
                "feature" + str(i) + ".json",
            )
            print(i, raw["total"])
            for r in raw["results"][:18]:
                if r["access"] == "public" and any(
                    a in r["title"].lower()
                    for a in ("levee", "reclam", "delta", "maintenance")
                ):
                    print(r["title"][:53], r["id"], str(r.get("url", ""))[:124])
        except (OSError, ValueError, AssertionError) as e:
            print(i, type(e).__name__)
