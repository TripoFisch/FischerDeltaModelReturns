// Depth-integrated local inertia on a staggered grid. Each face carries
// one signed discharge per unit width shared by its two neighbours.
import { readFileSync } from 'node:fs';

// Sorted subcell elevations. At rank j, depth averaged over the entire
// cell is (j * stage - sum of the lowest j beds) / sample count.
export function curve(beds) {
  const z = Float64Array.from(beds).sort(), n = z.length;
  const sum = new Float64Array(n+1), threshold = new Float64Array(n);
  for (let i=0; i<n; i++) {
    threshold[i] = (i*z[i]-sum[i])/n;
    sum[i+1] = sum[i]+z[i];
  }
  return {z, n, sum, threshold, rank:n};
}

export function volume(c, stage) {
  let j = c.n;
  while(j>0 && stage<c.z[j-1]) j--;
  return j ? (stage*j-c.sum[j])/c.n : 0;
}

export function level(c,v) {
  let j=c.rank;
  while(j>1 && v<c.threshold[j-1]) j--;
  while(j<c.n && v>=c.threshold[j]) j++;
  c.rank=j;
  return (v*c.n+c.sum[j])/j;
}

export function solve({ terrain, ridges, vector, field, depth, nx, ny, dx, dy, sea, tx, ty, dt, probes, dtout, drag, open, active, north, battery, river, discharge }) {
  const h = Float64Array.from(depth);
  const count = h.length;
  if (nx * ny !== count || dtout % dt !== 0 || tx.length !== sea.length || ty.length !== sea.length) {
    throw Error('Invalid grid, time step or weather series');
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
  for (let i = 1; i < sea.length; i++) {
    for (let t = 1; t <= steps; t++) {
      const p = t / steps;
      const wx = tx[i - 1] * (1 - p) + tx[i] * p;
      const wy = ty[i - 1] * (1 - p) + ty[i] * p;
      const drivers = field && field.components.map(a=>a[i-1]*(1-p)+a[i]*p);
      const head = sea[i - 1] * (1 - p) + sea[i] * p;
      for (const k of open) { eta[k]=head; water[k]=volume(cells[k],head); }
      const upperBay = battery[i - 1] * (1 - p) + battery[i] * p;
      for (const k of north) { eta[k]=upperBay; water[k]=volume(cells[k],upperBay); }
      const vol = (discharge[i - 1] * (1 - p) + discharge[i] * p) * dt;
      change[river] += vol / (dx * dy);
      exchange[2] += vol;
      net += vol / (dx * dy);
      gross += Math.abs(vol) / (dx * dy);

      if(vector) {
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
        const force=local*aperture;
        const w=vertical[e]?u:v;
        const cross=vector?0.5*(w[k]+w[l]):0;
        const axial=q[e]/section;
        const frictionSpeed=Math.sqrt(axial*axial+cross*cross);
        // Rougher surfaces come into contact only when submerged.
        const rough=Math.max(0,(bank[e]+aperture-1)/aperture);
        const loss=(drag+(0.03-drag)*rough)*dt*frictionSpeed/d;
        const flow=(q[e]+dt*(9.81*section*(z-r)/dl+force))/(1+loss);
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
  return { result, peakFlood, maxFloodArea, storageSeries, closure, exchange, storage: final * dx * dy, wet: idx.length, lost, peakCourant };
}

if (process.argv.includes('--solve')) process.stdout.write(JSON.stringify(solve(JSON.parse(readFileSync(0,'utf8')))));
