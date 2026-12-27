"""Reproduce the measured fish summaries on the December 27 public scorecard."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import mean

BASE = Path(__file__).resolve().parent.parent
MODEL = BASE.parents[1]


def data(folder, stem):
    return json.loads((BASE / f"{folder}_20261227" / (stem + ".json")).read_bytes())


def check(site):
    summary = {}
    for stem in ("forecast-days", "shared-days"):
        raw = (MODEL / "ui/src/ui/review" / (stem + ".json")).read_bytes()
        assert (site / ("sturgeon-" + stem + ".json")).read_bytes() == raw
        summary[stem] = sha256(raw).hexdigest()
    path = site / "dist/sturgeon"
    page = (path / "index.html").read_text(encoding="utf-8")
    text = (path / "index.md").read_text(encoding="utf-8")
    links = set()
    for part in (page, (path / "release-notes/index.html").read_text(encoding="utf-8")):
        links.update(re.findall(r'href="/sturgeon/lab-notebook/([\w-]+\.html)"', part))
    assert all((MODEL / "ui/public/lab-notebook" / target).is_file() for target in links)
    summary["notebook_links"] = len(links)
    panel = page.split('id="fish-evidence"', 1)[1].split('</section>', 1)[0]

    def verify(phrase):
        assert phrase in panel and phrase in text, phrase

    verify("14-day catch score · N/A")
    count = data("humboldt_habitat", "control")["published"]["regional"]
    assert len(count) == page.count('class="sc-habitat"') == 9
    supported = [region for region, values in count.items()
                 if any(values.get("counts", {}).get(k) for k in ("positive", "zero"))]
    assert supported == ["sf-bay-delta"]
    summary["regions_with_target_ratings"] = supported
    timing = data("buoy10", "timing")["years"]
    assert sorted(timing) == ["2023", "2024", "2025"]
    reduced = {}
    for year, values in timing.items():
        assert values["supported"] and values["season_ratio"] > 1
        months = values["months"]
        ratio = months["September"]["per_100"]["chinook"] / months["August"]["per_100"]["chinook"]
        assert 0 < ratio < 1
        reduced[year] = round(100 * ratio)
    verify(f"{min(reduced.values())}% to {max(reduced.values())}%")
    summary["september_percent_of_august"] = reduced
    passage = data("bonneville", "runs")["runs"]["april_may"]["years"]
    rows = [item for item in passage if 2020 <= item["year"] <= 2025]
    assert [item["year"] for item in rows] == list(range(2020, 2026))
    early = [-r["timing"]["season"]["d50"] for r in rows]
    assert min(early) > 0
    control = [abs(r["timing"]["calendar"]["d50"]) for r in rows]
    verify(f"{min(early)} to {max(early)} days early")
    verify(f"{mean(early):.1f} days, compared with {mean(control):.1f} days")
    summary["spring_early_days"] = early
    summary["control_absolute_days"] = control

    surveys = data("striped_bass", "footprint")
    for survey in ("DJFMP", "Baystudy"):
        row = surveys[survey]["bay"][-1]
        assert row["years"] == [2016, 2025]
        verify(f"{row['positive']:,} of {row['samples']:,}")
        summary[survey] = [row["positive"], row["samples"]]
        if survey == "DJFMP":
            verify(f"{row['areas']['suisun_bay']['positive']} of those {row['positive']}")
        else:
            assert sum(area["positive"] > 0 for area in row["areas"].values()) == 5
    breaches = data("humboldt_habitat", "observations")["reported_bay"]
    verify(f"{breaches['north_bay_breaches']:,} breaches")
    verify(f"{breaches['visual_and_drone_surveys']} surveys")
    assert breaches["reported_peak"] == [7, 8, 9]
    summary["humboldt"] = breaches
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Built tripofischwebpage site directory")
    args = parser.parse_args()
    print(json.dumps(check(args.site), indent=2))
