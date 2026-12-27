"""Check the public fish claims against the frozen interviews, tows and historical tests."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"habitat_scorecard_20261227"))
from verify_card import check, data


def evidence(site):
    original = check(site)
    base = site/"dist/sturgeon"
    page = (base/"index.html").read_text("utf8")
    text = (base/"index.md").read_text("utf8")
    panel = page.split('id="fish-evidence"', 1)[1].split("</section>", 1)[0]

    def verify(phrase):
        assert phrase in panel and phrase in text, phrase

    for region, case in (("ny-harbor", "hudson-bass-season"), ("puget-sound", "ballard-sockeye-passage"),
                         ("mississippi-atchafalaya", "red-drum-trawls"), ("columbia", "buoy10-oregon-timing"),
                         ("bay-delta", "striped-bass-survey-footprint"), ("humboldt-bay", "humboldt-habitat-fish")):
        detail = panel.split(f'id="fish-{region}"', 1)[1].split("</div>", 1)[0]
        assert f"/sturgeon/lab-notebook/{case}-20261227.html" in detail
        card = page.split(f'id="score-{region}"', 1)[1].split('class="sc-habitat"', 1)[1].split("</section>", 1)[0]
        assert f'href="#fish-{region}"' in card
    assert panel.count("<h4>") == 6

    trips = data("hudson_bass", "season")
    earlier = sum(r["positive"] for r in trips["fit"].values())/sum(r["trips"] for r in trips["fit"].values())
    score = trips["score"]
    assert set(trips["years"]) == {str(y) for y in range(2021, 2026)}
    verify(f"{score['total']['positive']:,} of {score['total']['trips']:,} boat trips")
    verify(f"{earlier:.0%} in 2014–19 to {score['rate']:.0%} in 2021–25")
    verify(f"{score['season']['expected']:.0f} trips with bass")
    verify(f"earlier catch rate gave {score['flat']['expected']:.0f}")
    assert score["season"]["brier"] > score["flat"]["brier"]
    fish = data("ballard_passage", "passage")
    delay = fish["delays"]["3"]
    assert not fish["passed"] and not delay["passed"] and fish["test"] == [2015, 2017, 2018, 2019]
    verify(f"{len(delay['runs'])} two-week totals in 2015 and 2017–19")
    daily = delay["bands"]["8-14"]
    assert daily["recent"]["year_rmse"]["2017"] > daily["calendar"]["year_rmse"]["2017"]
    verify(f"{delay['totals']['recent']['mae']:,.0f} fish on average")
    verify(f"steady missed by {delay['totals']['held']['mae']:,.0f}")
    tows = data("red_drum", "support")
    assert not any(block["qualified"] for block in tows.values())
    assert len(set().union(*(set(b["by_station"]) for b in tows.values()))) == 6
    n = sum(b["total"]["tows"] for b in tows.values())
    found = sum(b["total"]["detections"] for b in tows.values())
    verify(f"{found} of {n:,} trawls")
    regional = data("auburn_temperature", "regional")["regions"]
    requests = [row for r in regional.values() for row in r["requested"].values()]
    assert len(regional) == 9 and sum(not r["requested"] for r in regional.values()) == 4
    assert len(regional["sf-bay-delta"]["releases"]) == 7
    assert [k for k, r in regional.items() if r["weather_zones"] and r["releases"]] == ["sf-bay-delta"]
    passing = sum(r["shared_hours"] >= 480 for r in requests)
    verify(f"{passing} of {len(requests)} requested stations")
    assert not regional["puget-sound"]["requested"]["12113000"]["passes"]

    thermal = data("morgan_heat", "initial")["delays"]["2"]
    assert not thermal["decision"]["passed"]
    scores = thermal["scores"]
    second = scores["bands"]["8-14"]
    summer = scores["quarters"]["3"]["8-14"]
    assert summer["held"]["rmse"] < summer["start_weather"]["rmse"]
    verify(f"historical test of {second['starts']} starts")
    verify(f"error of {second['start_weather']['rmse']:.2f} °C")
    verify(f"Holding the last reading gave {second['held']['rmse']:.2f} °C")
    day = scores["lead"]["14"]["start_weather"]
    verify(f"{-day['p10']:.2f} °C too cold to {day['p90']:.2f} °C too warm")
    return dict(prior_checks=original, bass=score, sockeye=delay["totals"], tows=n, detections=found,
                stations=len(requests), passing=passing, temperatures=second, summer=summer, day14=day)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("site", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = evidence(args.site)
    print(result["prior_checks"]["notebook_links"], "notebook pages checked")
    with args.output.open("xb") as out:
        out.write((json.dumps(result, indent=2, allow_nan=False)+"\n").encode())
