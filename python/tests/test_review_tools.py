"""Exercise negative cases that a clean checkout and a complete wheel cannot show."""

from pathlib import Path
import runpy
import zipfile


TOOLS = Path(__file__).resolve().parents[2] / "tools"


def test_wheel_reports_stale_and_omitted_nested_sources(tmp_path):
    check = runpy.run_path(str(TOOLS / "check_wheel.py"))["check"]
    source = tmp_path / "python"
    plugin = source / "fdmr_plugins" / "coastal"
    plugin.mkdir(parents=True)
    (plugin / "__init__.py").write_bytes(b"")
    (plugin / "grid.py").write_bytes(b"version = 2\n")
    wheel = tmp_path / "test.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("fdmr_plugins/coastal/grid.py", b"version = 1\n")
    assert check(source, wheel) == [
        "Missing fdmr_plugins/coastal/__init__.py",
        "Stale fdmr_plugins/coastal/grid.py",
    ]


def test_local_links_resolve_from_the_page_and_preserve_snapshot_context():
    tools = runpy.run_path(str(TOOLS / "docs_index.py"))
    links = tools["local_paths"]
    page = Path("docs/design/example.md")
    text = """[section](#setup)
[external](https://example.com)
[format](../format.md#fields)
![figure](../a%20b.svg?version=2)
```md
[placeholder](missing.md)
```
"""
    expected = [("../format.md#fields", "docs/format.md"), ("../a%20b.svg?version=2", "docs/a b.svg")]
    assert list(links(page, text)) == expected
    assert list(links(tools["SNAPSHOT"] / page, text)) == expected


def test_timetable_displays_skipped_hours_and_distinguishes_an_absent_cycle():
    clock = runpy.run_path(str(TOOLS / "docs_index.py"))["clock"]
    assert clock(None) == "—"
    assert clock({"hours": [0, 6], "minute": 5}) == "00:05, 06:05"
    assert clock({"hours": list(range(1, 24)), "minute": 0}) == "Each hour at :00 except 00"
