// Same published centres on both decisions. This is an occupancy test, not a random seed count.
import {readFileSync, writeFileSync} from "node:fs";
import {resolve} from "node:path";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {DisplayWater} from "../../../ui/src/ui/displayWater.ts";
import {groundCells} from "../../../ui/src/compute-interface/floodplain.ts";

const fixture = JSON.parse(readFileSync(resolve(process.argv[2],"pulse.json")));
const selection = new URL("./browser.json", import.meta.url);
const browser = JSON.parse(readFileSync(selection));
const path = "regions/sf-bay-delta/display_water.json";
const map = readFileSync(path);
const old = new DisplayWater(JSON.parse(map));
const cells = groundCells(fixture.g).map(c => c.pool);
assert.deepEqual(cells, fixture.ground);
assert.equal(fixture.sha256, browser.geometry_sha256);
const potential = new Set(cells.filter(i=>old.contains(fixture.g[i].points[0])));
const regions = {};
for (const i of cells) {
  const name = fixture.g[i].id.split(":")[0];
  const entry = regions[name] ??= {ground:0,permanent_support:0};
  entry.ground++;
  if (potential.has(i)) entry.permanent_support++;
}
const table = browser.results.map(({step,miss,extra})=>{
  const target = new Set(fixture.steps[step]);
  const blocked = [...target].filter(i=>!potential.has(i)).length;
  const falseWet = [...potential].filter(i=>!target.has(i)).length;
  return {step, wet:target.size, oldMiss:blocked, oldFalseWet:falseWet, newMiss:miss, newFalseWet:extra};
});
writeFileSync(new URL("./support.json",import.meta.url),JSON.stringify({
  map_sha256:createHash("sha256").update(map).digest("hex"),regions,table
},null,2)+"\n");
