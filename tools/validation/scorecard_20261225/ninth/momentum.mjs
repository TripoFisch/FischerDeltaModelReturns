// Same staggered local-inertia update and subgrid wetting as the eighth
// replay. Keep the two horizontal forces on the old velocity time level.
import { readFileSync } from 'node:fs';
import { curve, level, volume } from '../eighth/storage.mjs';

export const coriolis=2*7.292115e-5*Math.sin(40.54*Math.PI/180);
export function acceleration(direction, transverse, rotation, pressure) {
  return pressure + (rotation ? (direction ? -1 : 1)*coriolis*transverse : 0);
}

export function solve({ transport, velocity, pressure, rotation, resistance, terrain, ridges, vector, field, depth, nx, ny, dx, dy, sea, tx, ty, dt, probes, dtout, drag, open, active, north, battery, river, discharge, section }, oceanFlux = null, waveStress = null) {
  const h = Float64Array.from(depth);
  const count = h.length;
  if (nx * ny !== count || dtout % dt !== 0 || tx.length !== sea.length || ty.length !== sea.length) {
    throw Error('Invalid grid, time step or weather series');
  }

  if (section && (section.length !== sea.length ||
      section.some(row => row.length !== open.length || !row.every(Number.isFinite)))) {
    throw Error('Invalid water levels along the nested boundary');
  }
  const eta = new Float64Array(count).fill(sea[0]);
  const change = new Float64Array(count);
  const a = [], b = [], axis = [], interior = [];
  const tidal = new Set([...open, ...north]);
  if (!open.length || battery.length !== sea.length || discharge.length !== sea.length ||
      !Number.isInteger(river) || tidal.has(river) || !active[river] || tidal.size !== open.length + north.length) throw Error('Invalid port');
  let exchange = [0, 0, 0];
  // The flood experiment supplies an explicit active mask including dry land.
  const enabled = k => active ? active[k] : h[k] > 0;
  for (let k = 0; k < count; k++) {
    if (!enabled(k)) continue;
    if (!tidal.has(k)) interior.push(k);
    for (const l of [k + 1, k + nx]) {
      if (l >= count || (l === k + 1 && l % nx === 0) || !enabled(l)) continue;
      a.push(k);
      b.push(l);
      axis.push(l === k + 1 ? 0 : 1);
    }
  }
  const from = Uint32Array.from(a), to = Uint32Array.from(b);
  const vertical = Uint8Array.from(axis), idx = Uint32Array.from(interior);
  // A radiation law can replace the normal discharge on the ocean faces.
  // A positive sign denotes the exterior on the low-index side.
  const exterior = new Uint8Array(count);
  if (oceanFlux) for (const k of open) exterior[k]=1;
  const boundary = Int8Array.from(from,(k,i)=>exterior[k]-exterior[to[i]]);
  const q = new Float64Array(from.length);
  const cells=terrain.map(beds => beds && curve(beds));
  const faces=ridges.map(beds => curve(beds));
  if (faces.length !== from.length) throw Error('Face count mismatch');
  const vol0=new Float64Array(count), water=new Float64Array(count);
  const speed = new Float64Array(from.length);
  const u=new Float64Array(count), v=new Float64Array(count);
  const bank=new Float64Array(from.length);
  for(let i=0; i<bank.length; i++) {
    const c=faces[i];
    bank[i]=c.z.filter(z=>z>=0).length/c.n;
  }
  // The velocity experiment transports velocity on its own face grid.
  // The divergence below still shares a single signed volume flux.
  const old = new Float64Array(from.length);
  const east=new Int32Array(count).fill(-1), northward=new Int32Array(count).fill(-1);
  const upstream=[];
  let maxTravel=0, limited=0;
  if (transport) {
    for(let e=0;e<from.length;e++) (vertical[e]?northward:east)[from[e]]=e;
    for(let e=0;e<from.length;e++){
      const k=from[e], links=vertical[e]?northward:east;
      upstream.push([k%nx ? links[k-1] : -1,(k+1)%nx ? links[k+1] : -1,
                   k>=nx ? links[k-nx] : -1,k+nx<count ? links[k+nx] : -1]);
    }
  }
  const storageSeries=[];
  let peakFlood=0, maxFloodArea=0, peakSection=0;
  function record() {
    let flood=0, area=0;
    for(const k of idx) {
      const c=cells[k];
      if(eta[k] <= 0 || c.z[c.n-1]<0) continue;
      for(let j=c.rank-1; j>=0 && c.z[j]>=0; j--) {
        if(eta[k]-c.z[j]>0.02) area+=1/c.n;
        flood+=(eta[k]-c.z[j])/c.n;
      }
    }
    peakFlood=Math.max(peakFlood,flood*dx*dy);
    maxFloodArea=Math.max(maxFloodArea,area*dx*dy);
    storageSeries.push(flood*dx*dy);
  }
  let lost = 0, net = 0, gross = 0, final = 0, peakDepth = 0;
  for (const k of idx) {
    vol0[k]=water[k]=volume(cells[k],sea[0]);
    eta[k]=level(cells[k],water[k]);
    peakDepth = Math.max(peakDepth, h[k] + eta[k]);
  }

  record();
  const result = [probes.map(k => eta[k])];
  const steps = dtout / dt;
  // Optional wave radiation stress divergence per unit water density (m²/s²).
  let waveForce;
  for (let i = 1; i < sea.length; i++) {
    for (let t = 1; t <= steps; t++) {
      const p = t / steps;
      const wx = tx[i - 1] * (1 - p) + tx[i] * p;
      const wy = ty[i - 1] * (1 - p) + ty[i] * p;
      const drivers = field && field.components.map(a=>a[i-1]*(1-p)+a[i]*p);
      const grad=pressure ? pressure.map(w=>w[i-1]*(1-p)+w[i]*p) : [0,0];
      const head = sea[i - 1] * (1 - p) + sea[i] * p;
      if (section) {
        for (let j=0; j<open.length; j++) {
          const k=open[j];
          eta[k]=section[i-1][j]*(1-p)+section[i][j]*p;
          water[k]=volume(cells[k],eta[k]);
        }
      } else {
        for (const k of open) { eta[k]=head; water[k]=volume(cells[k],head); }
      }
      const upperBay = battery[i - 1] * (1 - p) + battery[i] * p;
      for (const k of north) { eta[k]=upperBay; water[k]=volume(cells[k],upperBay); }
      const vol = (discharge[i - 1] * (1 - p) + discharge[i] * p) * dt;
      change[river] += vol / (dx * dy);
      exchange[2] += vol;
      net += vol / (dx * dy);
      gross += Math.abs(vol) / (dx * dy);

      if (waveStress && t === 1) waveForce=waveStress(i-1,eta,from,to,vertical,faces);
      if(velocity) old.set(speed);
      if(vector || rotation) {
        u.fill(0); v.fill(0);
        for(let e=0;e<from.length;e++) {
          const w=vertical[e]?v:u;
          w[from[e]]+=speed[e]/2;
          w[to[e]]+=speed[e]/2;
        }
      }
      for (let e = 0; e < from.length; e++) {
        const k = from[e], l = to[e], z = eta[k], r = eta[l];
        const face=faces[e], high=Math.max(z,r);
        let j=face.rank;
        while(j>0 && high<face.z[j-1]) j--;
        while(j<face.n && high>=face.z[j]) j++;
        face.rank=j;
        const aperture=j/face.n;
        const section=(high*j-face.sum[j])/face.n;
        if(j===0 || section<0.02*aperture) {
          q[e]=speed[e]=0;
          continue;
        }
        const dl=vertical[e]?dy:dx;
        const d=section/aperture;
        peakSection=Math.max(peakSection,d);
        const direction=vertical[e];
        const base=direction?wy:wx;
        const local=field ? base + field.west[e]*(drivers[direction]-base)
                           + field.sea[e]*(drivers[direction+2]-base) : base;
        const force=(waveStress ? local + waveForce[e] : local)*aperture;
        const w=vertical[e]?u:v;
        const cross=(vector || rotation)?0.5*(w[k]+w[l]):0;
        let axial=velocity?old[e]:q[e]/section;
        if(transport){
          const vx=direction?cross:axial, vy=direction?axial:cross;
          const ex=upstream[e][vx>0?0:1], ey=upstream[e][vy>0?2:3];
          const fx=Math.abs(vx)*dt/dx, fy=Math.abs(vy)*dt/dy;
          const travel=fx+fy;
          if(travel>1) limited++;
          maxTravel=Math.max(maxTravel,travel);
          // Upwind velocity, zero normal velocity at a closed edge and
          // zero transverse gradient at a solid side wall.
          const x=ex>=0?old[ex]:(direction?axial:0);
          const y=ey>=0?old[ey]:(direction?0:axial);
          axial+=(fx*(x-axial)+fy*(y-axial))/Math.max(1,travel);
        }
        const frictionSpeed=Math.sqrt(axial*axial+(vector?cross*cross:0));
        // Rougher surfaces come into contact only when submerged.
        const rough=Math.max(0,(bank[e]+aperture-1)/aperture);
        const body=acceleration(direction,cross,rotation,grad[direction]);
        const bed=resistance?9.81*0.025**2/Math.cbrt(d):drag;
        const loss=(bed+(0.03-bed)*rough)*dt*frictionSpeed/d;
        const flow=boundary[e] ? oceanFlux(z,r,d,aperture,boundary[e]) :
          ((velocity?axial*section:q[e])+dt*(section*(9.81*(z-r)/dl+body)+force))/(1+loss);
        // Bound all four outflows by the actual volume, including partly wet cells.
        const rate=0.24*dl/dt;
        q[e]=Math.max(-rate*water[l],Math.min(rate*water[k],flow));
        speed[e]=q[e]/section;
        change[k] -= dt * q[e] / dl;
        change[l] += dt * q[e] / dl;
      }

      for (let j = 0; j < idx.length; j++) {
        const k = idx[j];
        water[k]+=change[k];
        eta[k]=level(cells[k],water[k]);
        change[k] = 0;
        if (water[k] < -1e-8) lost++;
        peakDepth = Math.max(peakDepth, h[k] + eta[k]);
      }
      // All cells have the same area, so area cancels from relative closure.
      for (const k of open) {
        exchange[0] -= change[k] * dx * dy;
        net -= change[k];
        gross += Math.abs(change[k]);
        change[k] = 0;
      }
      for (const k of north) {
        exchange[1] -= change[k] * dx * dy;
        net -= change[k];
        gross += Math.abs(change[k]);
        change[k] = 0;
      }
    }
    const sample = probes.map(k => eta[k]);
    if (!sample.every(Number.isFinite)) throw Error('Invalid coastal water level');
    result.push(sample);
    record();
  }
  for (const k of idx) {
    if (!Number.isFinite(eta[k])) throw Error('Invalid depth');
    final += water[k]-vol0[k];
  }
  const peakCourant = Math.sqrt(9.81 * Math.max(peakSection, peakDepth)) * dt * Math.hypot(1 / dx, 1 / dy);
  const closure = Math.abs(final - net) / Math.max(gross, 1);
  return { result, ...(transport?{maxTravel,limited}:{}), peakFlood, maxFloodArea, storageSeries, closure, exchange, storage: final * dx * dy, wet: idx.length, lost, peakCourant };
}

if (process.argv.includes('--momentum')) process.stdout.write(JSON.stringify(solve(JSON.parse(readFileSync(0,'utf8')))));
