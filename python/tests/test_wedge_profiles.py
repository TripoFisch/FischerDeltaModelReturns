"""Rijkswaterstaat's salt at several depths (tools/validation/salt_wedge,
#179): counting and reading keep each sensor's depth apart, on made-up
replies shaped as the API's."""

import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "tools" / "validation" / "salt_wedge"
sys.path.insert(0, str(TOOL))

import profiles  # noqa: E402


def series(depth, years, instrument="8000", averaging="NVT", ref="NAP"):
    return {"AquoMetadata": {"Hoedanigheid": {"Code": "Cl"}, "Eenheid": {"Code": "mg/l"}, "MeetApparaat": {"Code": instrument},
                             "WaardeBewerkingsMethode": {"Code": averaging}},
            "WaarnemingMetadata": {"Bemonsteringshoogte": str(depth), "Referentievlak": ref},
            "AantalMetingenPerPeriodeLijst": [{"AantalMetingen": n, "Groeperingsperiode": {"Jaarnummer": y}} for y, n in years.items()]}


def test_counts_merge_a_depths_instruments_and_leave_out_averages():
    reply = {"AantalWaarnemingenPerPeriodeLijst": [
        series(-250, {2008: 100, 2009: 200}), series(-250, {2020: 50}, instrument="10250"),
        series(-700, {2009: 10}), series(-250, {2009: 7}, averaging="GEM24H")]}
    rows = profiles.summarise(profiles.counts(reply))
    top = next(r for r in rows if r["depth_cm"] == -250)
    assert (top["first"], top["last"], top["years"], top["readings"]) == (2008, 2020, 3, 350)
    assert [r["depth_cm"] for r in rows] == [-250, -700]  # shallowest first


def meting(t, v, depth, code="00"):
    return {"Tijdstip": t, "Meetwaarde": {"Waarde_Numeriek": v},
            "WaarnemingMetadata": {"Bemonsteringshoogte": str(depth), "Kwaliteitswaardecode": code}}


def test_readings_keep_depths_apart_and_drop_gaps_and_fill_values():
    reply = {"WaarnemingenLijst": [{"AquoMetadata": {"WaardeBewerkingsMethode": {"Code": "NVT"}}, "MetingenLijst": [
        meting("2026-11-20T01:10:00.000+01:00", 3000.0, -700), meting("2026-11-20T01:00:00.000+01:00", 2000.0, -250),
        meting("2026-11-20T01:00:00.000+01:00", 2500.0, -700), meting("2026-11-20T01:10:00.000+01:00", 99999.0, -450),
        meting("2026-11-20T01:20:00.000+01:00", 1.0, -250, code="99")]}]}
    got = profiles.readings(reply)
    t0 = 1795132800  # 2026-11-20T00:00Z
    assert got == [(t0, -700, 2500.0), (t0, -250, 2000.0), (t0 + 600, -700, 3000.0)]


def test_fetch_asks_in_thirty_day_pieces():
    asked = []

    def post(url, body, timeout):
        asked.append(body["Periode"])
        return None

    profiles.fetch("rotterdam.lekhaven", "chloride", "2026-09-01", "2026-11-27", post=post)
    assert len(asked) == 3 and asked[0]["Begindatumtijd"] == "2026-09-01T01:00:00.000+01:00"
