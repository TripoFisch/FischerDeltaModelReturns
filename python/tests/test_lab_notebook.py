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


def test_evidence_cannot_escape_repo():
    with pytest.raises(ValueError, match="repository science"):
        notebook.evidence_file(ROOT, "docs/../../private.json")


def test_prose_is_escaped():
    rendered = notebook.shell('<script>alert("x")</script>', "<p>Trusted generated content</p>")
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
