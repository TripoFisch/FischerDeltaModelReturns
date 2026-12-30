// Bundle the same draw path as the site. The test supplies a fixed north-up camera.
import { drawFrame } from "/src/ui/map.ts";
import { ParticleCanvas } from "/src/ui/particleCanvas.ts";
import { groundCells, wetCells } from "/src/compute-interface/floodplain.ts";

export function draw(input) {
  const el = document.querySelector("main");
  const map = {
    getContainer: () => el, getCanvasContainer: () => el, on() {}, off() {},
    getZoom: () => 12, getBearing: () => 0, getPitch: () => 0,
    getCenter: () => ({lng:-121.465, lat:38.225}), project: () => ({x:600,y:450})
  };
  const sink = new ParticleCanvas(map, "#458ad8");
  const original = sink.pushFlow.bind(sink);
  const parcel = sink.pushParcel.bind(sink);
  const canvas = el.querySelector("canvas"), ctx = canvas.getContext("2d");
  const pools = input.pools, ground = groundCells(pools);
  const net = { id:"delta", channels:0, geometry:{pools}, hidden:new Set(),
                place:k => [pools[k].lon,pools[k].lat], halfWidth:()=>0 };
  const mask = { reaches:new Set(["delta"]), contains:()=>false };
  const empty = {particleX:[],parcelX:[],meshes:[],lines:[],certainty:1};
  let flow=[], tracers=[];
  sink.pushFlow = (...args) => {flow.push(args);original(...args);};
  sink.pushParcel = (...args) => {tracers.push(args);parcel(...args);};
  function coverage() {
    const rgba = ctx.getImageData(0,0,canvas.width,canvas.height).data;
    let count=0;
    for (let j=3;j<rgba.length;j+=4) if (rgba[j]) count++;
    return count;
  }
  const results=[];
  const modes=["plain","depth","speed","temperature","sediment","salinity"];
  for (const frame of [...input.frames,input.frames[0]]) {
    for (const layer of modes) {
      flow=[];tracers=[];
      const synthetic = {temperature:18,sediment:45,salinity:2}[layer];
      const values = synthetic == null ? undefined : new Float64Array(pools.length).fill(synthetic);
      const wet = wetCells(ground, Float64Array.from(frame.volume), pools.length, layer, values);
      const nf = {
        ...wet,id:"delta",certainty:1,particleElement:ground.map(c=>c.pool),
        particlePool:[],parcelElement:[],particleFraction:[],velocity:[]
      };
      const f = {...empty,layer,networks:[nf]};
      const counts = drawFrame(map, {}, f, [net], [], new Map(), mask, false, sink);
      if (counts.omitted || flow.length !== frame.want.length) throw Error("wrong count "+layer);
      for(let j=0;j<flow.length;j++) {
        const p=pools[frame.want[j]];
        if(flow[j][0] !== p.lon || flow[j][1] !== p.lat) throw Error("address");
        if(layer!=="plain" && (typeof flow[j][3]!=="string" || /NaN/.test(flow[j][3]))) throw Error("colour "+layer);
      }
      const pixels=coverage();
      if ((pixels>0) !== !!frame.want.length) throw Error("invisible or stale "+layer);
      results.push({step:frame.step, layer, centres:flow.length, pixels, sample:flow[0]?.[3]});
    }
  }
  const k=ground[100].pool;
  const parcelFrame = {
    ...empty,layer:"contaminant",
    networks:[{id:"delta",particleElement:[],parcelElement:[k],parcelFraction:[0],parcelConcentration:[.02]}]
  };
  const support = drawFrame(map, {}, parcelFrame, [net], [], new Map(), mask, false, sink);
  if(support.unmatchedParcels!==1 || tracers.length!==1 || tracers[0][0]!==pools[k].lon ||
     tracers[0][1]!==pools[k].lat || !coverage()) throw Error("moved tracer");
  return {ground:ground.length, pools:pools.length, tracer_unchanged:true, results};
}
