// Reuse the existing pool-point receipts and the production display mask.
import {strict as assert} from "node:assert";
import {readFileSync, writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {join} from "node:path";
import {gzipSync} from "node:zlib";
import {DisplayWater} from "../../../ui/src/ui/displayWater.ts";
import {exposedBanks} from "./guard.ts";

const [folder, archive] = process.argv.slice(2);
const load = p => JSON.parse(readFileSync(p, "utf8"));
const inputs = load(new URL("../water_support_20261230/inputs.json", import.meta.url));
const fixture = a => Buffer.from(a.buffer,a.byteOffset,a.byteLength);
const num = x => fixture(new Float64Array([x]));
const hash = data => createHash("sha256").update(data).digest("hex");
const blank = () => ({dryStarts:0, starts:0, steps:0, more:0, moves:[0,0], dry:[0,0], stuck:[0,0]});
const receipt = {}, cost = {};
for (const [name,fields] of Object.entries(inputs)) {
  const src=load(join("regions",name,"display_water.json"));
  const display=new DisplayWater(src), raw=display.poolBankSegments();
  const patch=readFileSync(join(folder,name+".json"));
  const edit=JSON.parse(patch);
  assert.equal(hash(fixture(raw)),edit.source);
  const t0=performance.now();
  const updated=await exposedBanks(raw,async k=> k===edit.source ? JSON.parse(patch) : undefined);
  cost[name]=performance.now()-t0;
  assert.equal(hash(fixture(updated)),edit.target);
  writeFileSync(join(folder,name+".packet"),fixture(updated));
  assert.equal(await exposedBanks(raw,async()=>undefined),raw);
  assert.equal(await exposedBanks(raw,async()=>{throw Error("offline");}),raw);
  assert.equal(await exposedBanks(raw,async()=>({...edit,source:"stale"})),raw);
  assert.equal(await exposedBanks(raw,async()=>({...edit,target:"bad"})),raw);
  assert.equal(await exposedBanks(raw,async()=>({...edit,remove:[0,4]})),raw);
  const changed=raw.slice(); changed[16]+=1e-7;
  assert.equal(await exposedBanks(changed,async()=>edit),changed);
  const pools=[];
  for (const [reach,checksum] of Object.entries(fields.geometry)) {
    const ref=readFileSync(join(archive,name,reach+".json"));
    assert.equal(hash(ref),checksum);
    pools.push(...(JSON.parse(ref).pools??[]).map(p=>p.points??[]).filter(p=>p.length));
  }
  const payload = Buffer.concat([num(raw.length/4),fixture(raw),num(updated.length/4),
    fixture(updated),...pools.flatMap(p=>[num(p.length),fixture(Float64Array.from(p.flat()))])]);
  const runs={};
  for (const seed of ["773316326456799","217393461728857"]) {
    const child=spawnSync(join(folder,"pair"),[seed],{input:payload,maxBuffer:150*1024**2});
    assert.equal(child.status,0,String(child.stderr));
    const data=child.stdout, rows=[blank(),blank()];
    const enabled=[];
    let pos=0;
    for (const pool of pools) for (const [idx,start] of pool.entries()){
      const r=rows[idx%2];
      if (!display.contains(start)){r.dryStarts++;pos+=33*60;continue;}
      r.starts++;
      let previous=start;
      const moves=[0,0];
      for (let j=0;j<60;j++){
        const status=data[pos+32];
        for(let k=0;k<2;k++){
          const at=pos+k*16;
          const end=[data.readDoubleLE(at),data.readDoubleLE(at+8)];
          if (!display.contains(end))r.dry[k]++;
          if (status & (1<<k))moves[k]++;
          if (k===1){
            if (status & 16){r.more++;enabled.push(...previous,...end);}
            previous=end;
          }
        }
        r.steps++;pos+=33;
      }
      for(let k=0;k<2;k++){r.moves[k]+=moves[k];if (!moves[k])r.stuck[k]++;}
    }
    assert.equal(pos,data.length);
    const lines=fixture(Float64Array.from(enabled));
    writeFileSync(join(folder,name+"-"+seed+".bin"),lines);
    runs[seed]={rows,walk_sha256:hash(data),new_steps_sha256:hash(lines)};
    console.log(name,seed.slice(0,3),rows.map(r=>[r.starts,r.dryStarts,r.moves[1]-r.moves[0],r.more,...r.dry,...r.stuck].join(" ")).join(" | "));
  }
  receipt[name]={source:edit.source,target:edit.target,pools:pools.length,bytes:patch.length,gzip:gzipSync(patch).length,runs};
}
writeFileSync(join(folder,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
writeFileSync(join(folder,"cost.json"),JSON.stringify(cost,null,2)+"\n");
