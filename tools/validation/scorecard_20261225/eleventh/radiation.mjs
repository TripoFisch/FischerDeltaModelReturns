// Depth-limited, stationary wave fields recomputed at each six-minute forcing record.
// Default to the larger energy where local and measured wind seas overlap.
import { readFileSync } from 'node:fs';
import { solve } from '../ninth/momentum.mjs';

const g = 9.81;
export function dispersion(h, period) {
  const w = 2*Math.PI/period;
  const r = w*w*h/g;
  let x = Math.sqrt(r)+r;
  for (let j=0; j<5; j++) {
    const t = Math.tanh(x);
    x -= (x*t-r)/(t+x*(1-t*t));
  }
  const n = 0.5+x/Math.sinh(2*x);
  return [n, n*w*h/x];
}

// S divided by density. Hs is the spectral significant height.
export function stress(hs2,n,x,y) {
  const e = g*hs2/16;
  return [e*(n*(1+x*x)-0.5), e*(n*(1+y*y)-0.5), e*n*x*y];
}

export function coastal(cfg, observe = null, incomingFlux = null) {
  const {nx,ny,dx,dy,depth,open,waves:w,probes,active} = cfg;
  const cells=depth.length;
  const zeros=()=>new Float64Array(cells);
  const boundary=zeros(), h=zeros(), energy=zeros(), flux=zeros();
  const xx=zeros(), yy=zeros(), xy=zeros();
  const east=zeros(), north=zeros();
  east.fill(Infinity); north.fill(Infinity);
  for(const k of open) boundary[k]=1;
  let force;
  const checks={gaps:w.gaps, maxHs:0, maximumRatio:0, probes:probes.slice(0,4).map(()=>[])};

  // Sweep in the direction of propagation. For a uniform incoming field
  // the upwind weights sum to one. A dry or blocked neighbour supplies zero.
  function sweep(x,y,period,height,growth,eta,index) {
    const ax=Math.abs(x)/dx, ay=Math.abs(y)/dy;
    const ds=1/(ax+ay), px=ax*ds, py=ay*ds;
    const ix=x>=0?1:-1, iy=y>=0?1:-1;
    flux.fill(0);
    for(let j=0;j<ny;j++) {
      const row=iy>0?j:ny-1-j;
      for(let i=0;i<nx;i++) {
        const k=row*nx+(ix>0?i:nx-1-i);
        if(h[k]<0.15) continue;
        const [n,cg]=dispersion(h[k],period);
        const u=k-ix, v=k-iy*nx;
        const fromX=i>0 && Math.min(eta[u],eta[k])>east[ix>0?u:k]+0.15 ? flux[u] : 0;
        const fromY=j>0 && Math.min(eta[v],eta[k])>north[iy>0?v:k]+0.15 ? flux[v] : 0;
        // The ocean is on the east and south. Only an incoming ray can
        // prescribe a buoy value. The local wind sea starts at zero fetch.
        const incoming=height>0 && boundary[k] &&
          ((x<0 && k%nx===nx-1) || (y>0 && (k<nx || !active[k-nx])));
        // A nested domain receives the parent's Hs² times group speed
        // only on inflowing sides. Never add a second local wave growth
        // increment for the same distance at a prescribed boundary.
        const edge = incomingFlux && ((i===0 && px>1e-12) || (j===0 && py>1e-12));
        const hs2=edge ? incomingFlux(index,k,height>0)/cg :
          incoming ? height*height : (px*fromX+py*fromY)/cg+growth*ds;
        const cap=(w.gamma*h[k])**2;
        // Optional nested experiment. Propagate only the local energy left
        // after breaking against the shared limit. Add stress tensors in
        // their own directions, without sending swell through the wind ray.
        if(cfg.splitSeas && !height && energy[k]>0) {
          const local=Math.min(hs2,Math.max(0,cap-energy[k]));
          flux[k]=cg*local;
          if(!local) continue;
          const [a,b,c]=stress(local,n,x,y);
          xx[k]+=a; yy[k]+=b; xy[k]+=c;
          energy[k]+=local;
          checks.maxHs=Math.max(checks.maxHs,Math.sqrt(energy[k]));
          checks.maximumRatio=Math.max(checks.maximumRatio,Math.sqrt(energy[k])/h[k]);
          continue;
        }
        const limited=Math.min(hs2,cap);
        flux[k]=cg*limited;
        if(limited<=energy[k]) continue;
        energy[k]=limited;
        [xx[k], yy[k], xy[k]]=stress(limited,n,x,y);
        checks.maxHs=Math.max(checks.maxHs,Math.sqrt(limited));
        checks.maximumRatio=Math.max(checks.maximumRatio,Math.sqrt(limited)/h[k]);
      }
    }
    if (observe) observe(index, height>0, flux);
  }

  function update(i,eta,from,to,vertical,faces) {
    if(!force) {
      force=new Float64Array(from.length);
      // Block rays if the median ridge still stands above the water.
      for(let e=0;e<from.length;e++) {
        const f=faces[e];
        (vertical[e]?north:east)[from[e]]=f.z[f.n>>1];
      }
    }
    for(let k=0;k<cells;k++) h[k]=active[k]?Math.max(0,depth[k]+eta[k]):0;
    energy.fill(0); xx.fill(0); yy.fill(0); xy.fill(0);
    if(w.offshore && w.height[i]>0) {
      const d=w.bearing[i];
      sweep(-Math.sin(d),-Math.cos(d),w.period[i],w.height[i],0,eta,i);
    }
    const [vx,vy]=w.wind[i], speed=Math.hypot(vx,vy);
    if(w.local && speed>0.1) {
      // USACE CEM II-2-36. Wind input adds Hs² per metre. Use a
      // representative 10 km fetch for period, not for wave height.
      const friction=speed*Math.sqrt(0.001*(1.1+0.035*speed));
      const period=Math.max(1,0.751*Math.cbrt(10000*friction/g**2));
      sweep(vx/speed,vy/speed,period,0,(0.0413*friction)**2/g,eta,i);
    }
    for(let j=0;j<checks.probes.length;j++) checks.probes[j].push(Math.sqrt(energy[probes[j]]));
    // -div(S)/rho at each shared momentum face. Neumann continuation
    // of shear stress at the domain edges and on the dry side of banks.
    function transverse(k,step,dl) {
      const lo=step===1 ? k%nx>0 : k>=nx;
      const hi=step===1 ? k%nx<nx-1 : k<cells-nx;
      return ((hi && h[k+step]>=0.15 ? xy[k+step] : xy[k])-
              (lo && h[k-step]>=0.15 ? xy[k-step] : xy[k]))/(2*dl);
    }
    for(let e=0;e<force.length;e++) {
      const k=from[e], l=to[e], v=vertical[e];
      if(h[k]<0.15 || h[l]<0.15) {force[e]=0;continue;}
      const normal=v?yy:xx;
      const step=v?1:nx, dl=v?dx:dy;
      force[e]=(normal[k]-normal[l])/(v?dy:dx)-
        (transverse(k,step,dl)+transverse(l,step,dl))/2;
    }
    return force;
  }
  return {update,checks};
}

if(process.argv.includes('--ocean')) {
  const cfg=JSON.parse(readFileSync(0,'utf8'));
  if(cfg.edge!=='fixed') throw Error('Expected a fixed ocean level');
  const field=cfg.waves && coastal(cfg);
  const r=solve(cfg,null,field?.update);
  if(field) r.waves=field.checks;
  process.stdout.write(JSON.stringify(r));
}
