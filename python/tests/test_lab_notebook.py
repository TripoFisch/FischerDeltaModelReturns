"""Public notebook evidence must be complete, local and byte-identical."""
import hashlib
import importlib.util
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("lab_notebook", ROOT / "tools/lab_notebook.py")
notebook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notebook)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for key, value in attrs if key in {"href", "src"})


def test_every_public_page_and_evidence_resolves_without_github():
    files = notebook.build()
    manifest = json.loads(files["manifest.json"])
    for entry in manifest["entries"]:
        assert hashlib.sha256(files[f"records/{entry['id']}.json"]).hexdigest() == entry["record_sha256"]
        for evidence in entry["evidence"]:
            assert files[evidence["url"]] == (ROOT / evidence["source"]).read_bytes()
            assert hashlib.sha256(files[evidence["url"]]).hexdigest() == evidence["sha256"]
    for name, data in files.items():
        if not name.endswith(".html"):
            continue
        parser = Links()
        parser.feed(data.decode())
        for url in parser.urls:
            if not url.startswith(("/", "#", "https://")):
                assert url.split("#")[0] in files, (name, url)
    # Explicit decisions must reach static pages and the reader's metadata.
    index = files["index.html"].decode("utf-8")
    for entry_id, label, css in (
        ("coastal-currents-20261204", "Withheld", "b-warn"),
        ("coastal-transport-feasibility-20261204", "Rejected", "b-bad"),
    ):
        page = files[f"{entry_id}.html"].decode("utf-8")
        assert f'<span class="b {css}">{label}</span>' in page
        assert 'Sound / Kept</span>' not in page
        assert '<span class="b b-bad">Do not promote</span>' in page
        assert 'Retain / Keep</span>' not in page
        row = index.split(f'data-id="{entry_id}"', 1)[1].split('>', 1)[0]
        assert f'data-phy-lbl="{label}" data-phy-cls="{css}"' in row
        assert 'data-outcome="no-promote"' in row
        assert 'data-dec-lbl="Do not promote" data-dec-cls="b-bad"' in row


def test_evidence_cannot_escape_repo():
    with pytest.raises(ValueError, match="repository science"):
        notebook.evidence_file(ROOT, "docs/../../private.json")


@pytest.mark.parametrize("filename", ["retained.log", "retained.sha256", "SHA256SUMS"])
def test_retained_logs_and_checksums_download_as_exact_plain_text(tmp_path, filename):
    entries = tmp_path / notebook.ENTRIES
    entries.mkdir(parents=True)
    (entries.parent / "coverage.json").write_text("[]", encoding="utf-8")
    palette = tmp_path / "ui/public/palette.css"
    palette.parent.mkdir(parents=True)
    palette.write_bytes(b"/* fixture */")
    source = Path("tools/validation/fixture") / filename
    target = tmp_path / source
    target.parent.mkdir(parents=True)
    payload = b"Retained output\r\n<script>literal evidence only</script>\r\n"
    target.write_bytes(payload)
    entry = json.loads((ROOT / notebook.ENTRIES / "coastal-currents-20261204.json").read_text(encoding="utf-8"))
    entry["evidence"] = [{"label": "Retained original bytes", "path": source.as_posix()}]
    (entries / (entry["id"] + ".json")).write_text(json.dumps(entry), encoding="utf-8")
    files = notebook.build(tmp_path)
    record = json.loads(files["manifest.json"])["entries"][0]["evidence"][0]
    assert record["url"].endswith(filename + ".txt")
    assert files[record["url"]] == payload
    assert record["sha256"] == hashlib.sha256(payload).hexdigest()
    assert payload.decode() not in files[entry["id"] + ".html"].decode()


def test_prose_is_escaped():
    rendered = notebook.shell('<script>alert("x")</script>', "<p>Trusted generated content</p>")
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered


def test_negated_gains_and_retained_controls_cannot_reverse_verdicts():
    entry = {
        "physics": "Conservation is preserved, but the candidate is rejected.",
        "physics_verdict": "rejected",
        "prediction": "No improved current or forecast score is established.",
        "prediction_verdict": "not-evaluated",
        "decision": "Reject the candidate and retain the production carrier.",
        "decision_verdict": "reject",
    }
    assert notebook.verdict_badge(entry, "physics") == ("Rejected", "b-bad")
    assert notebook.verdict_badge(entry, "prediction") == ("Not evaluated", "b-muted")
    assert notebook.verdict_badge(entry, "decision") == ("Do not promote", "b-bad", "no-promote")


@pytest.mark.parametrize("verdict", [None, [], {}, 1, "Withheld", "unknown"])
@pytest.mark.parametrize("subject", ["physics", "prediction", "decision"])
def test_verdict_rejects_unknown_values_and_non_strings(subject, verdict):
    path = ROOT / notebook.ENTRIES / "coastal-currents-20261204.json"
    entry = json.loads(path.read_text(encoding="utf-8"))
    entry[f"{subject}_verdict"] = verdict
    with pytest.raises(ValueError, match=f"{subject}_verdict must be one of"):
        notebook.validate(entry, path, ROOT)


@pytest.mark.parametrize("subject", ["physics", "prediction", "decision"])
def test_missing_verdict_is_not_inferred_from_prose(subject):
    path = ROOT / notebook.ENTRIES / "coastal-currents-20261204.json"
    entry = json.loads(path.read_text(encoding="utf-8"))
    del entry[f"{subject}_verdict"]
    with pytest.raises(ValueError, match=f"{subject}_verdict must be one of"):
        notebook.validate(entry, path, ROOT)


def test_restored_observations_and_rejected_candidate_have_honest_public_badges():
    files = notebook.build()
    for name, label in (
        ("radar-validation-restoration-20261205", "Not evaluated"),
        ("coastal-join-compatibility-20261205", "Do not promote"),
    ):
        page = files[f"{name}.html"].decode("utf-8")
        assert f'>{label}</span>' in page
        assert '>Local / Mixed</span>' not in page


def test_recent_studies_have_notebook_evidence():
    """A page can be valid while an entire new study is absent."""
    entries = [json.loads(path.read_bytes()) for path in (ROOT / notebook.ENTRIES).glob("*.json")]
    sources = {item["path"] for entry in entries for item in entry["evidence"]}
    reviews = ROOT / "tools/validation/scorecard_20261225"
    required = {
        path.relative_to(ROOT).as_posix()
        for folder in [reviews, *reviews.iterdir(), ROOT / "tools/validation/forecast_horizons",
                       ROOT / "tools/validation/field_outlook_20261227",
                       ROOT / "tools/validation/bonneville_20261227",
                       ROOT / "tools/validation/river_forcing_20261227",
                       ROOT / "tools/validation/buoy10_20261227",
                       ROOT / "tools/validation/buoy10_confirmation_20261227",
                       ROOT / "tools/validation/delta_thermal_20261227",
                       ROOT / "tools/validation/green_passaic_20261227",
                       ROOT / "tools/validation/columbia_thermal_20261227",
                       ROOT / "tools/validation/striped_bass_20261227",
                       ROOT / "tools/validation/network_salt_units_20261227",
                       ROOT / "tools/validation/network_weather_20261227",
                       ROOT / "tools/validation/humboldt_habitat_20261227",
                       ROOT / "tools/validation/longview_weather_20261227",
                       ROOT / "tools/validation/field_release_20261227",
                       ROOT / "tools/validation/habitat_scorecard_20261227",
                       ROOT / "tools/validation/issued_water_20261227",
                       ROOT / "tools/validation/upstream_heat_20261227",
                       ROOT / "tools/validation/hudson_bass_20261227",
                       ROOT / "tools/validation/harbor_heat_20261227",
                       ROOT / "tools/validation/thermal_reproduction_20261227",
                       ROOT / "tools/validation/pompton_20261227",
                       ROOT / "tools/validation/pompton_flow_20261227",
                       ROOT / "tools/validation/hudson_bass_heat_20261227",
                       ROOT / "tools/validation/red_drum_20261227",
                       ROOT / "tools/validation/morgan_heat_20261227",
                       ROOT / "tools/validation/sound_heat_20261227",
                       ROOT / "tools/validation/ballard_passage_20261227",
                       ROOT / "tools/validation/auburn_temperature_20261227",
                       ROOT / "tools/validation/observations_release_20261227",
                       ROOT / "tools/validation/observations_cards_20261227",
                       ROOT / "tools/validation/runner_imports_20261227",
                       ROOT / "tools/validation/passage_analogues_20261227",
                       ROOT / "tools/validation/buoy10_returns_20261227",
                       ROOT / "tools/validation/thermal_gaps_20261227",
                       ROOT / "tools/validation/willamette_heat_20261227",
                       ROOT / "tools/validation/harbor_forecast_20261227",
                       ROOT / "tools/validation/harbor_encounters_20261227",
                       ROOT / "tools/validation/lagoon_habitat_20261227",
                       ROOT / "tools/validation/gulf_river_20261227",
                       ROOT / "tools/validation/willamette_extension_20261227",
                       ROOT / "tools/validation/willamette_seasons_20261227",
                       ROOT / "tools/validation/bonneville_returns_20261227",
                       ROOT / "tools/validation/release_212_20261227",
                       ROOT / "tools/validation/watershed_20261227",
                       ROOT / "tools/validation/watershed_flow_20261227",
                       ROOT / "tools/validation/bay_clock_20261227",
                       ROOT / "tools/validation/bay_marsh_20261227",
                       ROOT / "tools/validation/bay_november_20261227",
                       ROOT / "tools/validation/bay_seasons_20261227",
                       ROOT / "tools/validation/bay_port_20261227",
                       ROOT / "tools/validation/bay_martinez_20261227",
                       ROOT / "tools/validation/bay_flood_20261227",
                       ROOT / "tools/validation/bay_section_20261227",
                       ROOT / "tools/validation/bay_thermometers_20261227",
                       ROOT / "tools/validation/bay_antioch_20261227",
                       ROOT / "tools/validation/bay_emmaton_20261227",
                       ROOT / "tools/validation/bay_cadence_20261227",
                       ROOT / "tools/validation/bay_sacramento_20261227",
                       ROOT / "tools/validation/bay_arrivals_20261227",
                       ROOT / "tools/validation/bay_wilkins_20261227",
                       ROOT / "tools/validation/bay_confluence_20261227",
                       ROOT / "tools/validation/bay_inlet_20261227",
                       ROOT / "tools/validation/bay_feather_storage_20261227",
                       ROOT / "tools/validation/bay_feather_shapes_20261227",
                       ROOT / "tools/validation/bay_thermal_year_20261227",
                       ROOT / "tools/validation/bay_freeport_heat_20261227",
                       ROOT / "tools/validation/bay_temperature_pair_20261227",
                       ROOT / "tools/validation/bay_finite_wave_20261227",
                       ROOT / "tools/validation/bay_inlet_salt_20261227",
                       ROOT / "tools/validation/bay_fork_stage_20261227",
                       ROOT / "tools/validation/bay_sutter_levels_20261227",
                       ROOT / "tools/validation/bay_fork_water_20261227",
                       ROOT / "tools/validation/bay_sutter_publication_20261227",
                       ROOT / "tools/validation/bay_martinez_head_20261227",
                       ROOT / "tools/validation/bay_cross_channel_20261227",
                       ROOT / "tools/validation/bay_gate_wave_20261227",
                       ROOT / "tools/validation/bay_gate_tide_20261227",
                       ROOT / "tools/validation/bay_gate_inertia_20261227",
                       ROOT / "tools/validation/bay_slough_prism_20261227",
                       ROOT / "tools/validation/bay_slough_energy_20261227",
                       ROOT / "tools/validation/bay_slough_bends_20261227",
                       ROOT / "tools/validation/bay_miner_seasons_20261227",
                       ROOT / "tools/validation/bay_mallard_sensors_20261228",
                       ROOT / "tools/validation/bay_mallard_provisional_20261228",
                       ROOT / "tools/validation/bay_mallard_sections_20261228",
                       ROOT / "tools/validation/bay_mallard_outlook_20261228",
                       ROOT / "tools/validation/bay_marsh_restart_20261228",
                       ROOT / "tools/validation/bay_marsh_cooling_20261228",
                       ROOT / "tools/validation/bay_marsh_air_20261228",
                       ROOT / "tools/validation/bay_marsh_heat_exchange_20261228",
                       ROOT / "tools/validation/bay_marsh_flux_20261228",
                       ROOT / "tools/validation/bay_seasonal_heat_20261228",
                       ROOT / "tools/validation/bay_thermal_consensus_20261228",
                       ROOT / "tools/validation/bay_mallard_supply_20261228",
                       ROOT / "tools/validation/bay_outage_continuity_20261228",
                       ROOT / "tools/validation/bay_delta_signal_20261228",
                       ROOT / "tools/validation/bay_tidal_flux_20261228",
                       ROOT / "tools/validation/bay_channel_shapes_20261228",
                       ROOT / "tools/validation/bay_fork_pressure_20261228",
                       ROOT / "tools/validation/newberg_portability_20261227"]
        if folder.is_dir()
        for path in folder.iterdir()
        if path.name in {"README.md", "protocol.md", "selection.md", "fortnight.md",
                         "thermal-cycle.md", "flow-memory.md", "shared.md", "spring.md",
                         "temperature.md", "passage-heat.md", "thermometers.md", "paired.md",
                         "travel.md", "prospective.md", "timing.md", "weeks.md", "tide.md", "tide-catch.md", "oregon.md",
                         "matched.md", "green.md", "passaic.md", "transition.md", "aligned.md",
                         "memory.md", "official.md", "changes.md", "spatial.md", "calendar.md",
                         "renewal.md", "measured.md", "salinity.md", "conversion.md", "replay.md", "precision.md",
                         "golden-horn.md", "barriers.md", "reopening.md",
                         "entrance.md", "fish.md", "missing.md", "variant.md",
                         "heating.md", "airport.md", "habitat.md", "agency.md", "arrival.md", "daily.md",
                         "interviews.md", "boats.md", "decay.md", "budget.md", "adjustment.md", "water.md", "trawls.md", "weather.md", "initial.md", "forward.md", "geometry.md", "sockeye.md", "tukwila.md", "alternate.md", "requested.md",
                         "return-rate.md"}
    }
    assert required
    assert not required - sources, f"Missing experiment evidence: {sorted(required - sources)}"

def test_public_search_and_reader_views_share_the_same_record():
    files = notebook.build()
    root = notebook.PUBLIC_ROOT
    urls = [node.text for node in ElementTree.fromstring(files["sitemap.xml"]).findall(".//{*}loc")]
    pages = [name for name in files if name.endswith(".html")]
    assert len(set(urls)) == len(urls) == len(pages)
    for file in pages:
        url = root + ("" if file == "index.html" else file)
        assert url in urls
        head = files[file].decode().split("</head>")[0]
        assert head.count('src="/u/script.js"') == head.count('src="/assets/engaged-time.js"') == 1
        tracker = re.search(r'<script [^>]*src="/u/script.js"[^>]*>', head).group()
        assert 'data-website-id="e683271e-79c6-4a90-a35f-d687b6d03cec"' in tracker
        assert 'data-host-url="/u"' in tracker and 'data-domains="tripofisch.com"' in tracker
        for flag in ("do-not-track", "performance", "exclude-search", "exclude-hash"):
            assert f'data-{flag}="true"' in tracker
        assert 'href="https://tripofisch.com/sturgeon/llms.txt"' in head
        assert b'href="https://tripofisch.com/privacy/"' in files[file]
        assert head.count('rel="canonical"') == 1 and f'rel="canonical" href="{url}"' in head
        assert f'property="og:url" content="{url}"' in head
        markdown = file.removesuffix(".html") + ".md"
        assert files[markdown].startswith(b"# ") and f'href="{root}{markdown}"' in head
        scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head)
        assert len(scripts) == 1
        subject, crumbs = json.loads(scripts[0])["@graph"]
        assert subject["url"] == crumbs["itemListElement"][-1]["item"] == url
        if subject["@type"] == "Article":
            assert subject["encoding"]["contentUrl"].removeprefix(root) in files
            assert url.encode() in files["index.md"]


def test_original_forecast_eligibility_source_stays_frozen():
    manifest = json.loads(notebook.build()["manifest.json"])
    record = next(e for e in manifest["entries"] if e["id"] == "forecast-eligibility-20261226")
    source = next(e for e in record["evidence"] if e["source"].endswith("/tidal_scores.py"))
    assert source["sha256"] == "c54ebb739b7cfd9a7b4fc7f642753326d03625ba9847ac1e1217e43293ff5481"
