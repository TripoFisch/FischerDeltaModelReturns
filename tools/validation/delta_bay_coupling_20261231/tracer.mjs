// Run the built production worker with real WebAssembly in a private Node fixture.
// All fetches resolve to local, pinned paths. No browser session or network is used.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { setTimeout as pause } from "node:timers/promises";

const [cycle, assets, result, launchesFile] = process.argv.slice(2);
const worker = path.join(assets, readdirSync(assets).find(s => /^worker-.*\.js$/.test(s)));
const hash = value => createHash("sha256").update(value).digest("hex");
const prefix = "https://fixture.invalid/20261231T0115Z/versions/ours/";
const issued = path.join(cycle, "versions/ours");
const ix = JSON.parse(readFileSync(path.join(issued, "index.json")));
const requests = new Set(), errors = [], steps = [];

globalThis.self = globalThis;
globalThis.fetch = async raw => {
    const u = new URL(raw);
    if (u.protocol === "file:") {
        const file = fileURLToPath(u);
        assert(path.dirname(file) === assets && file.endsWith(".wasm"));
        return new Response(readFileSync(file), {headers: {"Content-Type": "application/wasm"}});
    }
    assert(u.href.startsWith(prefix));
    const name = u.href.slice(prefix.length);
    assert(name && !name.includes("..") && !name.startsWith("/"));
    requests.add(name);
    try {
        return new Response(readFileSync(path.join(issued,name)));
    } catch {
        errors.push("unexpected file " + name);
        return new Response(null, {status:404});
    }
};
let handler, ready, frame, seq = 0;
globalThis.addEventListener = (event,fn) => {
    assert.equal(event,"message");
    handler = fn;
};
globalThis.postMessage = (input,transfer) => {
    const msg = structuredClone(input,{transfer});
    if (msg.type === "error") errors.push(msg.message);
    if (msg.type === "ready") ready = msg;
    if (msg.type === "frame") frame = msg;
};
await import(pathToFileURL(worker));
async function command(data) {
    await handler({data:{...data,seq:++seq}});
    assert.deepEqual(errors,[]);
    assert.equal(frame.seq,seq);
}
const t = s => Date.parse(s)/1000;
await command({type:"open",cycle:prefix.slice(0,-1),reach:"river",particles:60});
for (let i=0; i<200 && frame.meshes.length!==2; i++) await pause(20);
assert.deepEqual(errors,[]);
assert.equal(ready.now,t(ix.now));
assert.equal(frame.meshes.length,2);

const launch = JSON.parse(readFileSync(launchesFile));
for (const site of launch.launches) {
    await command({type:"clear"});
    await command({type:"seek",t:launch.stamp});
    await command({type:"release",x:0,...site.release,start:launch.stamp,
                   duration:0,mass:1,halfLife:null,view:1});
    for(const minutes of [15,60,120]) {
        await command({type:"seek",t:launch.stamp+60*minutes});
        assert.equal(frame.t,launch.stamp+60*minutes);
        const b=frame.massBalance;
        const total=["inWater","pastEnd","decayed","pumped","diverted","toSea","toOcean",
                     "inCanals","downCanals","onBed","lostAtJoin","toAir","uptake","buried","recovered"]
            .map(k=>b[k]).concat(b.ashore).reduce((a,c)=>a+c,0);
        const n=frame.networks.find(m=>m.id==="delta");
        const bay=frame.meshes.find(m=>m.id==="bay");
        const coast=frame.meshes.find(m=>m.id==="coast");
        assert(n && bay && coast);
        steps.push({label:site.label,minutes,released:b.released,total,lostAtJoin:b.lostAtJoin,
                    toOcean:b.toOcean,toSea:b.toSea,network:n.parcelElement.length,
                    bay:bay.parcelTriangle.length,coast:coast.parcelTriangle.length,
                    positions:[hash(bay.parcelWeights),hash(coast.parcelWeights)]});
    }
}
assert.deepEqual(errors,[]);
writeFileSync(result,JSON.stringify({worker:hash(readFileSync(worker)),requests:requests.size,steps},null,2)+"\n");
console.log("Passive transfers",steps.length,"checks",requests.size,"files");
