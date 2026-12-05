"""Public notebook evidence must be complete, local and byte-identical."""
import hashlib
import importlib.util
import json
from html.parser import HTMLParser
from pathlib import Path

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


def test_prose_is_escaped():
    rendered = notebook.shell('<script>alert("x")</script>', "<p>Trusted generated content</p>")
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered


@pytest.mark.parametrize("verdict,label", [("withheld", "Withheld"), ("rejected", "Rejected")])
def test_explicit_physics_verdict_overrides_negated_favorable_words(verdict, label):
    text = "Not a consistent reconstruction; do not promote despite improved seam alignment."
    # Preserve legacy inference, but never let it override a recorded decision.
    assert notebook.classify_physics(text) == ("Sound / Kept", "b-good")
    assert notebook.physics_badge({"physics": text}) == notebook.classify_physics(text)
    assert notebook.physics_badge({"physics": text, "physics_verdict": verdict})[0] == label


@pytest.mark.parametrize("verdict", [None, [], {}, 1, "Withheld", "unknown"])
def test_physics_verdict_rejects_unknown_values_and_non_strings(verdict):
    path = ROOT / notebook.ENTRIES / "coastal-currents-20261204.json"
    entry = json.loads(path.read_text(encoding="utf-8"))
    entry["physics_verdict"] = verdict
    with pytest.raises(ValueError, match="physics_verdict must be withheld or rejected"):
        notebook.validate(entry, path, ROOT)
