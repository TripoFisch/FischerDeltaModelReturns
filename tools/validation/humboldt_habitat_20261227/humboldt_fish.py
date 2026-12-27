"""Separate actual aggregate observations from synthetic field checks."""

from pathlib import Path
import argparse
import json
from tempfile import TemporaryDirectory

from fdmr_plugins.biology import fishing
from humboldt_water import REGION, HERE, checked, save

CONTROL = "93d1287a1ea43464a6ada6508c29091f4e0bf1c7"


def run_fixture(region, config, reach, day, fields, kind="1d-tidal-network"):
    with TemporaryDirectory() as d:
        folder = Path(d)
        (folder / reach).mkdir()
        (folder / reach / (day + ".json")).write_text(json.dumps(fields, allow_nan=False), "utf8")
        index = dict(
            cycle="fixture", now=day + "T00:00Z", reaches=[dict(id=reach, kind=kind, time=dict(days=[day]))]
        )
        result = fishing.forecast(region, folder, index)
        return {species: result["species"][species]["days"][0] for species in config}


def cases():
    target = "california_halibut"
    protected = "green_sturgeon_protected"
    output = {}
    for name, fields in [
        ("missing_water", {}),
        ("no_temperature", dict(salinity=[25.0])),
        ("no_salinity", dict(temperature=[14.0])),
        ("within", dict(salinity=[25.0], temperature=[14.0])),
        ("high_temperature", dict(salinity=[25.0], temperature=[23.0])),
        ("high_salt", dict(salinity=[36.0], temperature=[14.0])),
    ]:
        result = run_fixture(REGION, [target, protected], "tidal", "2026-07-01", fields)
        a, g = result[target], result[protected]
        advisory = a["bite_advisory"]
        output[name] = dict(
            halibut_habitat=a["best_score"],
            halibut_advisory=advisory["bite_score"],
            state=advisory["bite_state"],
            green_in_range=g["reaches"].get("tidal"),
        )
    return output


def evidence(folder):
    refs = checked(folder, "fetch.jsonl")
    page = (folder / "university.html").read_text("utf8")
    assert refs["university.html"]["url"] == "https://digitalcommons.humboldt.edu/etd/2592/"
    # Verify the transcription against the public abstract. No tag locations needed.
    for token in (
        "Boeberitz, Olivia S.",
        "August 2024",
        "December 2025",
        "Twenty-three",
        "7 northern",
        "16 southern",
        "609 visual",
        "1,335 green",
        "July",
        "September",
        "Humboldt Bay",
    ):
        assert token in page
    active = fishing.load(REGION)["green_sturgeon_protected"]["months"]
    # The abstract gives a peak period, not a month-by-month count.
    return dict(
        receipts=refs,
        source_revision=CONTROL,
        reported_bay=dict(
            tagged_individuals=23,
            north=7,
            south=16,
            visual_and_drone_surveys=609,
            north_bay_breaches=1335,
            reported_peak=[7, 8, 9],
        ),
        allowed_months=active,
        months_excluded=sorted(set(range(1, 13)) - set(active)),
        individual_water_matches=None,
        halibut_deployment_denominator=None,
        synthetic_cases=cases(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    report = evidence(parser.parse_args().folder)
    save(HERE / "observations.json", report)
    print(report["synthetic_cases"])
