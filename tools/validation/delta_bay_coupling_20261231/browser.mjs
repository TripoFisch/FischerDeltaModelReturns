// Run the built production worker with real WebAssembly in a private Node fixture.
// All fetches resolve to local, pinned paths. No browser session or network is used.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { setTimeout as pause } from "node:timers/promises";

const [cycle, assets, result] = process.argv.slice(2);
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

function record(label) {
    const meshes = {};
    for (const m of frame.meshes) {
        const speed = m.particleSpeed;
        assert(speed.length>0 && speed.every(Number.isFinite));
        assert(m.particleTriangle.length===speed.length && m.particleWeights.length===2*speed.length);
        assert(m.particleWeights.every(Number.isFinite));
        meshes[m.id] = {
            count: speed.length,
            hash: hash(speed),
            location: hash(m.particleWeights),
            mean: speed.reduce((a,b)=>a+b,0) / speed.length,
            finiteValues: m.particleValue?.filter(Number.isFinite).length ?? 0
        };
    }
    const n = frame.networks.find(n=>n.id==="delta");
    assert(n && n.velocity.length>0 && n.velocity.some(Number.isFinite));
    steps.push({label,t:frame.t,words:frame.words,meshes,delta:hash(n.velocity)});
}

async function seek(label,at) {
    await command({type:"seek", t:at});
    assert.equal(frame.t,at);
    record(label);
}
const first = t("2026-12-31T03:00:00Z");
record("issue");
await seek("history",first-3*3600);
await seek("preserved",first-3600);
await seek("first",first);
for (const view of [2,3,1]) {
    await command({type:"view",view});
    await seek("view-"+view,first+3*3600);
}
for (const layer of ["salinity","temperature","speed"]) {
    await command({type:"layer",layer});
    record(layer);
}
await seek("tomorrow",first+86400);
await seek("last",Math.min(first+335*3600,ready.end));
await seek("end",ready.end);
await seek("repeat",first);
const m = frame.meshes.find(m=>m.id==="bay");
const mesh = {id:m.id, triangle:m.particleTriangle[0], w1:m.particleWeights[0], w2:m.particleWeights[1]};
await command({type:"release",x:0,mesh,start:first,duration:0,mass:1,halfLife:null,view:1});
await seek("after-release",first+2*3600);
const balance = frame.massBalance;
const total = ["inWater","pastEnd","decayed","pumped","diverted","toSea","toOcean",
               "inCanals","downCanals","onBed","lostAtJoin","toAir","uptake","buried","recovered"]
    .map(k=>balance[k]).concat(balance.ashore).reduce((a,b)=>a+b,0);
assert(Math.abs(balance.released-1)<1e-8 && Math.abs(total-1)<1e-7);
assert.equal(balance.lostAtJoin,0);
for (const m of ["bay","coast"]) {
    for (const day of ["2026-12-31.fdf","2026-12-31.views.fdf","2027-01-14.fdf"]) {
        assert(requests.has(m+"/"+day));
    }
}
assert.deepEqual(errors,[]);
writeFileSync(result,JSON.stringify({worker:hash(readFileSync(worker)),count:requests.size,
    ready:[ready.start,ready.now,ready.end],steps,release:{total,lostAtJoin:balance.lostAtJoin}},null,2)+"\n");
console.log("Production worker passed",steps.length,"frames",requests.size,"files",total,"kg");
