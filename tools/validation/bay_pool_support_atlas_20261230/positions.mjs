// Recheck only archived positions against the actual browser containment rule.
import { strict as assert } from "node:assert";
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { DisplayWater } from "../../../ui/src/ui/displayWater.ts";

const [archive, dest] = process.argv.slice(2);
const load = file => JSON.parse(readFileSync(file,"utf8"));
const pinned = load(new URL("../water_support_20261230/inputs.json",import.meta.url));
const masks = {};
for (const [name,item] of Object.entries(pinned)) {
  const source = load(join("regions",name,"display_water.json"));
  const water = new DisplayWater(source);
  const base = name === "sf-bay-delta" ? new DisplayWater({
    ...source, geojson: {...source.geojson, features:source.geojson.features.filter(f=>f.properties?.study!=="marsh-water-20261230")}
  }) : water;
  const out = [];
  for(const [reach,sha] of Object.entries(item.geometry)) {
    const raw = readFileSync(join(archive,name,reach+".json"));
    assert.equal(createHash("sha256").update(raw).digest("hex"),sha);
    for(const pool of JSON.parse(raw).pools??[]) {
      const points = pool.points??[];
      out.push({reach,id:pool.id,points,wet:points.map(p=>water.contains(p)),base:points.map(p=>base.contains(p))});
    }
  }
  masks[name]=out;
}
writeFileSync(dest,JSON.stringify(masks));
