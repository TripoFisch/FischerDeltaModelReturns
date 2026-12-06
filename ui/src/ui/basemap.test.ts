import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { BASEMAP_REVISION, basemapUrl } from "./basemap.ts";

test("both map styles use the same stable revised archive URL", () => {
  const source = readFileSync(new URL("./map.ts", import.meta.url), "utf8");
  const body = source.match(/function basemapStyle\([\s\S]*?\n}/)![0];
  const base = "https://example.test/sturgeon/region/";
  const style = new Function("BASE", "basemapUrl", "layers", "namedFlavor", `${stripTypeScriptTypes(body)}; return basemapStyle;`)(base, basemapUrl, () => [], (x: string) => x);
  const dark = style("test-region", "dark"), light = style("test-region", "light");
  const expected = `pmtiles://${base}basemap/test-region.pmtiles?v=${BASEMAP_REVISION}`;
  assert.equal(dark.sources.protomaps.url, expected);
  assert.equal(light.sources.protomaps.url, expected);
  assert.equal(style("test-region", "dark").sources.protomaps.url, expected);
  assert.notEqual(expected, `pmtiles://${base}basemap/test-region.pmtiles`);
  assert.equal(dark.sprite, `${base}basemap/assets/sprites/v4/dark`);
  assert.equal(light.sprite, `${base}basemap/assets/sprites/v4/light`);
});
