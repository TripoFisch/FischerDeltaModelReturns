import { strict as assert } from "node:assert";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { DisplayWater } from "../../../ui/src/ui/displayWater.ts";

const [folder, binary] = process.argv.slice(2);
const inputs = JSON.parse(readFileSync(join(folder, "probes.json"), "utf8"));
const polygon = (x, right) => [[[x,1],[right,1],[right,3],[x,3],[x,1]]];
function verify(region, source, tests) {
  const mask = new DisplayWater(source);
  const packet = mask.poolBankSegments();
  const path = join(folder, "edges.bin");
  const steps = join(folder, "steps.txt");
  writeFileSync(path, Buffer.from(packet.buffer, packet.byteOffset, packet.byteLength));
  writeFileSync(steps, tests.map(t => t.line.flat().join(" ")).join("\n"));
  const values = execFileSync(binary,[path,steps],{encoding:"utf8"}).trim();
  const answers = values ? values.split("\n") : [];
  assert.equal(tests.length, answers.length);
  let blocked=0;
  let accepted=0;
  const samples=tests.map((t,i) => {
    const [a,b]=t.line;
    const wet = Array.from({length:11},(_,j) => mask.contains(a.map((u,k)=>u+(b[k]-u)*j/10)));
    const clear=answers[i]==="true";
    if (wet.every(Boolean)) {
      accepted++;
      if (!clear) blocked++;
    }
    return {wet:wet.every(Boolean),clear};
  });
  return {region,edges:packet.length/4,accepted,blocked,samples};
}
const synthetic=verify("test",{
  schema:1,scope:"display-only",reaches:["a"],coverage_bbox:[0,0,6,4],
  geojson:{type:"FeatureCollection",features:[{type:"Feature",geometry:{type:"MultiPolygon",coordinates:[polygon(1,3),polygon(2,5)]}}]}
},[{line:[[1.9,2],[2.1,2]]},{line:[[1.1,2],[1.8,2]]},{line:[[.9,2],[1.1,2]]}]);
assert.deepEqual(synthetic.samples,[{wet:true,clear:false},{wet:true,clear:true},{wet:false,clear:false}]);
const result = {};
for (const [name,tests] of Object.entries(inputs)) {
  const src=JSON.parse(readFileSync(join("regions",name,"display_water.json"),"utf8"));
  result[name]=verify(name,src,tests);
  console.log(name,tests.length,result[name].accepted,result[name].blocked);
}
writeFileSync(join(folder,"browser.json"),JSON.stringify({synthetic,result},null,1)+"\n");
