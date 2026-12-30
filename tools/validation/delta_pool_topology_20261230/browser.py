"""Compare the actual GeoJSON passed to all three views. No basemap or network."""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

data = json.loads(Path("regions/sf-bay-delta/pool_polygons.json").read_bytes())
pools = [{"id": k, "polygons": v["polygons"]} for k, v in data.items()]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("SHELL_BIN"), headless=True)
    page = browser.new_page()
    page.route("**/*", lambda route: route.abort())
    page.on("pageerror", lambda err: print(str(err)[:180]))
    page.add_style_tag(path="ui/public/palette.css")
    page.add_script_tag(path=sys.argv[1])
    result = page.evaluate("pools => PoolTest.run(pools)", pools)
    assert result["names"] == list(data) + ["check", "legacy"]
    assert result["alpha"] == [255, 0, 0, 255]
    print(json.dumps(dict(chromium=browser.version, **result)))
    browser.close()
