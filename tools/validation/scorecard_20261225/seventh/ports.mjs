// Depth-integrated local inertia on a staggered grid. Each face carries
// one signed discharge per unit width shared by its two neighbours.
import { readFileSync } from 'node:fs';

function solve({ depth, nx, ny, dx, dy, sea, tx, ty, dt, probes, dtout, drag, open, active, north, battery, river, discharge }) {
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
  let lost = 0, net = 0, gross = 0, final = 0, peakDepth = 0;
  for (const k of idx) {
    eta[k] = Math.max(-h[k], sea[0]);
    peakDepth = Math.max(peakDepth, h[k] + eta[k]);
  }

  const result = [probes.map(k => eta[k])];
  const steps = dtout / dt, friction = drag * dt;
  for (let i = 1; i < sea.length; i++) {
    for (let t = 1; t <= steps; t++) {
      const p = t / steps;
      const wx = tx[i - 1] * (1 - p) + tx[i] * p;
      const wy = ty[i - 1] * (1 - p) + ty[i] * p;
      const head = sea[i - 1] * (1 - p) + sea[i] * p;
      for (const k of open) eta[k] = Math.max(-h[k], head);
      const upperBay = battery[i - 1] * (1 - p) + battery[i] * p;
      for (const k of north) eta[k] = Math.max(-h[k], upperBay);
      const vol = (discharge[i - 1] * (1 - p) + discharge[i] * p) * dt;
      change[river] += vol / (dx * dy);
      exchange[2] += vol;
      net += vol / (dx * dy);
      gross += Math.abs(vol) / (dx * dy);

      for (let e = 0; e < from.length; e++) {
        const k = from[e], l = to[e], z = eta[k], r = eta[l];
        const d = Math.min(h[k], h[l]) + Math.max(z, r);
        if (d < 0.02) {
          q[e] = 0;
          continue;
        }
        const dl = vertical[e] ? dy : dx;
        const wind = vertical[e] ? wy : wx;
        const bank = active && Math.min(h[k], h[l]) <= 0;
        const resistance = bank ? dt * 0.03 : friction;
        const flow = (q[e] + dt * (9.81 * d * (z - r) / dl + wind)) /
          (1 + resistance * Math.abs(q[e]) / (d * d));
        // Limit each of four outgoing faces to 24% of the donor volume.
        const upper = 0.24 * dl / dt * Math.max(0, h[k] + z);
        const lower = -0.24 * dl / dt * Math.max(0, h[l] + r);
        q[e] = Math.max(lower, Math.min(upper, flow));
        change[k] -= dt * q[e] / dl;
        change[l] += dt * q[e] / dl;
      }

      for (let j = 0; j < idx.length; j++) {
        const k = idx[j];
        eta[k] += change[k];
        change[k] = 0;
        if (h[k] + eta[k] < -1e-8) lost++;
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
  }
  for (const k of idx) {
    if (!Number.isFinite(eta[k])) throw Error('Invalid depth');
    final += eta[k] - Math.max(-h[k], sea[0]);
  }
  const peakCourant = Math.sqrt(9.81 * peakDepth) * dt * Math.hypot(1 / dx, 1 / dy);
  const closure = Math.abs(final - net) / Math.max(gross, 1);
  return { result, closure, exchange, storage: final * dx * dy, wet: idx.length, lost, peakCourant };
}

const cfg = JSON.parse(readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(solve(cfg)));
