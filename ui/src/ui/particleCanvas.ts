// Direct high-DPI 2D canvas particle renderer: drawing only (specification 8.4).
// Eliminates per-frame GeoJSON object allocation, worker structured-cloning, and
// MapLibre geojson-vt quadtree re-tiling while supporting volume-tier shapes
// (circle / triangle / square), zoom-scaled radii, speed-based plain-water opacity,
// concentration-scaled plume translucency, and sub-detection trace floor cutoff.

import type { Map as MapLibreMap } from "maplibre-gl";

const DEG2RAD = Math.PI / 180;

/** Ambient water-volume marker shape: 0 = circle (~0.1M m³ rivers/sloughs),
 *  1 = triangle (~1M m³ straits/lakes/shoals), 2 = square (~10M m³ deep bays/shelf). */
export type ParticleShape = 0 | 1 | 2;

/** Practical fluorometer / visual trace floor: 10^-4 mg/L = 0.1 µg/L (0.1 ppb).
 *  Parcels diluted below this concentration are omitted visually while remaining
 *  100% accounted in the compute engine's mass balance. */
export const MIN_VISIBLE_LOG_MGL = -4.0;

export function volumeShapeFor(kind: "line" | "channel" | "pool" | "mesh", metricM: number): ParticleShape {
  if (kind === "line") return 0;
  if (kind === "channel") return Number.isFinite(metricM) && metricM >= 250 ? 1 : 0;
  if (kind === "pool") return 1;
  return Number.isFinite(metricM) && metricM >= 8 ? 2 : 1;
}

export function mercatorX(lon: number, worldPx: number): number {
  return ((lon + 180) / 360) * worldPx;
}

export function mercatorY(lat: number, worldPx: number): number {
  const clamped = Math.max(-85.05112878, Math.min(85.05112878, lat));
  const sin = Math.sin(clamped * DEG2RAD);
  return (0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)) * worldPx;
}

export function lerpClamped(z: number, z0: number, z1: number, v0: number, v1: number): number {
  if (z <= z0) return v0;
  if (z >= z1) return v1;
  return v0 + ((v1 - v0) * (z - z0)) / (z1 - z0);
}

function parseHexRgb(h: string): [number, number, number] {
  return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
}

const byteHex = Array.from({ length: 256 }, (_, i) => i.toString(16).padStart(2, "0"));
const toHex = (r: number, g: number, b: number) =>
  `#${byteHex[Math.round(Math.max(0, Math.min(255, r)))]}${byteHex[Math.round(Math.max(0, Math.min(255, g)))]}${byteHex[Math.round(Math.max(0, Math.min(255, b)))]}`;

export function pollutantHexAt(
  logMgL: number,
  certainty: number,
  stops: readonly [number, string][] = [[-6, "#5b2a86"], [-4, "#b5338a"], [-2, "#f26a4f"], [0, "#fde74c"]],
): string {
  const fadeRgb = (hex: string): [number, number, number] => {
    const [r, g, b] = parseHexRgb(hex);
    const c = Math.max(0, Math.min(1, certainty));
    return [r * c + 154 * (1 - c), g * c + 167 * (1 - c), b * c + 180 * (1 - c)];
  };
  if (logMgL <= stops[0][0]) {
    const [r, g, b] = fadeRgb(stops[0][1]);
    return toHex(r, g, b);
  }
  for (let i = 1; i < stops.length; i++) {
    if (logMgL <= stops[i][0]) {
      const [x0, c0] = stops[i - 1];
      const [x1, c1] = stops[i];
      const t = (logMgL - x0) / (x1 - x0);
      const a = fadeRgb(c0);
      const b = fadeRgb(c1);
      return toHex(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t);
    }
  }
  const [r, g, b] = fadeRgb(stops[stops.length - 1][1]);
  return toHex(r, g, b);
}

/** Concentration-scaled plume opacity: 0 below the 0.1 ppb trace floor, ramping
 *  smoothly from faint translucent mist (0.05) at 10^-4 mg/L to 0.88 at >= 1 mg/L. */
export function pollutantAlphaAt(logMgL: number): number {
  if (!Number.isFinite(logMgL) || logMgL < MIN_VISIBLE_LOG_MGL) return 0;
  const norm = Math.max(0, Math.min(1, (logMgL - MIN_VISIBLE_LOG_MGL) / (0 - MIN_VISIBLE_LOG_MGL)));
  return 0.05 + 0.83 * norm * norm;
}

function appendShapePath(ctx: CanvasRenderingContext2D, shape: ParticleShape, coords: number[], r: number): void {
  const tau = Math.PI * 2;
  if (shape === 0) {
    for (let j = 0; j < coords.length; j += 2) {
      const x = coords[j], y = coords[j + 1];
      ctx.moveTo(x + r, y);
      ctx.arc(x, y, r, 0, tau);
    }
  } else if (shape === 1) {
    const rt = r * 1.26;
    const dx = rt * 0.866;
    const dy = rt * 0.55;
    for (let j = 0; j < coords.length; j += 2) {
      const x = coords[j], y = coords[j + 1];
      ctx.moveTo(x, y - rt);
      ctx.lineTo(x + dx, y + dy);
      ctx.lineTo(x - dx, y + dy);
      ctx.closePath();
    }
  } else {
    const rs = r * 0.96;
    const side = rs * 2;
    for (let j = 0; j < coords.length; j += 2) {
      ctx.rect(coords[j] - rs, coords[j + 1] - rs, side, side);
    }
  }
}

export interface ParticleSink {
  beginFrame(certainty: number, rings: boolean, ringStroke: string): void;
  pushFlow(lon: number, lat: number, speed: number, col: string | undefined, shape?: ParticleShape): void;
  pushParcel(lon: number, lat: number, logMgL: number): void;
  endFrame(): void;
}

export class ParticleCanvas implements ParticleSink {
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D | null;
  private map: MapLibreMap;
  private plainColor: string;

  // Flat reusable typed buffers to avoid per-frame GC churn.
  private flowLon = new Float64Array(32768);
  private flowLat = new Float64Array(32768);
  private flowSpeed = new Float32Array(32768);
  private flowShape = new Uint8Array(32768);
  private flowCol: (string | undefined)[] = new Array(32768);
  private flowCount = 0;

  private parcelLon = new Float64Array(8192);
  private parcelLat = new Float64Array(8192);
  private parcelLogC = new Float32Array(8192);
  private parcelCount = 0;

  private certainty = 1;
  private rings = true;
  private ringStroke = "#ff8c42";
  private onCamera = () => this.paint();

  constructor(map: MapLibreMap, plainColor: string) {
    this.map = map;
    this.plainColor = plainColor;
    this.canvas = document.createElement("canvas");
    this.canvas.className = "fdmr-particle-canvas";
    this.canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;";
    this.ctx = this.canvas.getContext("2d");
    map.getCanvasContainer().appendChild(this.canvas);
    map.on("move", this.onCamera);
    map.on("resize", this.onCamera);
  }

  setPlainColor(color: string): void {
    this.plainColor = color;
    this.paint();
  }

  beginFrame(certainty: number, rings: boolean, ringStroke: string): void {
    this.flowCount = 0;
    this.parcelCount = 0;
    this.certainty = certainty;
    this.rings = rings;
    this.ringStroke = ringStroke;
  }

  pushFlow(lon: number, lat: number, speed: number, col: string | undefined, shape: ParticleShape = 0): void {
    const i = this.flowCount;
    if (i >= this.flowLon.length) {
      const next = this.flowLon.length * 2;
      const nLon = new Float64Array(next);
      const nLat = new Float64Array(next);
      const nSpd = new Float32Array(next);
      const nShp = new Uint8Array(next);
      nLon.set(this.flowLon);
      nLat.set(this.flowLat);
      nSpd.set(this.flowSpeed);
      nShp.set(this.flowShape);
      this.flowLon = nLon;
      this.flowLat = nLat;
      this.flowSpeed = nSpd;
      this.flowShape = nShp;
      this.flowCol.length = next;
    }
    this.flowLon[i] = lon;
    this.flowLat[i] = lat;
    this.flowSpeed[i] = speed;
    this.flowShape[i] = shape;
    this.flowCol[i] = col;
    this.flowCount = i + 1;
  }

  pushParcel(lon: number, lat: number, logMgL: number): void {
    if (!Number.isFinite(logMgL) || logMgL < MIN_VISIBLE_LOG_MGL) return;
    const i = this.parcelCount;
    if (i >= this.parcelLon.length) {
      const next = this.parcelLon.length * 2;
      const nLon = new Float64Array(next);
      const nLat = new Float64Array(next);
      const nC = new Float32Array(next);
      nLon.set(this.parcelLon);
      nLat.set(this.parcelLat);
      nC.set(this.parcelLogC);
      this.parcelLon = nLon;
      this.parcelLat = nLat;
      this.parcelLogC = nC;
    }
    this.parcelLon[i] = lon;
    this.parcelLat[i] = lat;
    this.parcelLogC[i] = logMgL;
    this.parcelCount = i + 1;
  }

  endFrame(): void {
    this.paint();
  }

  paint(): void {
    const ctx = this.ctx;
    if (!ctx) return;
    const container = this.map.getContainer();
    const w = container.clientWidth;
    const h = container.clientHeight;
    if (w <= 0 || h <= 0) return;
    const dpr = Math.min(2, globalThis.devicePixelRatio || 1);
    const pw = Math.round(w * dpr);
    const ph = Math.round(h * dpr);
    if (this.canvas.width !== pw || this.canvas.height !== ph) {
      this.canvas.width = pw;
      this.canvas.height = ph;
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (this.flowCount === 0 && this.parcelCount === 0) return;

    const zoom = this.map.getZoom();
    const unrotated = this.map.getBearing() === 0 && this.map.getPitch() === 0;
    const worldPx = 512 * 2 ** zoom;
    const center = this.map.getCenter();
    const centerPx = this.map.project(center);
    const cx0 = mercatorX(center.lng, worldPx) - centerPx.x;
    const cy0 = mercatorY(center.lat, worldPx) - centerPx.y;
    const pad = 6;

    // 1. Ambient flow particles: batch by (colour/speed bucket, volume shape).
    if (this.flowCount > 0) {
      const r = lerpClamped(zoom, 6, 12, 0.85, 2.45);
      const colouredBuckets: [globalThis.Map<string, number[]>, globalThis.Map<string, number[]>, globalThis.Map<string, number[]>] = [
        new globalThis.Map(),
        new globalThis.Map(),
        new globalThis.Map(),
      ];
      // 8 speed-opacity buckets x 3 volume shapes = <= 24 draw calls for 15k markers.
      const plainBuckets: number[][][] = [
        Array.from({ length: 8 }, () => []),
        Array.from({ length: 8 }, () => []),
        Array.from({ length: 8 }, () => []),
      ];

      for (let i = 0; i < this.flowCount; i++) {
        const lon = this.flowLon[i];
        const lat = this.flowLat[i];
        let x: number;
        let y: number;
        if (unrotated) {
          x = mercatorX(lon, worldPx) - cx0;
          y = mercatorY(lat, worldPx) - cy0;
        } else {
          const p = this.map.project([lon, lat]);
          x = p.x;
          y = p.y;
        }
        if (x < -pad || x > w + pad || y < -pad || y > h + pad) continue;
        const shp = (this.flowShape[i] <= 2 ? this.flowShape[i] : 0) as ParticleShape;
        const col = this.flowCol[i];
        if (col !== undefined) {
          const cmap = colouredBuckets[shp];
          let arr = cmap.get(col);
          if (!arr) {
            arr = [];
            cmap.set(col, arr);
          }
          arr.push(x, y);
        } else {
          const s = this.flowSpeed[i];
          const frac = Number.isFinite(s) ? Math.max(0, Math.min(1, s / 1.5)) : 0;
          const b = Math.min(7, Math.floor(frac * 7.999));
          plainBuckets[shp][b].push(x, y);
        }
      }

      ctx.fillStyle = this.plainColor;
      for (const shp of [0, 1, 2] as const) {
        for (let b = 0; b < 8; b++) {
          const coords = plainBuckets[shp][b];
          if (!coords.length) continue;
          ctx.globalAlpha = 0.35 + (0.55 * (b + 0.5)) / 8;
          ctx.beginPath();
          appendShapePath(ctx, shp, coords, r);
          ctx.fill();
        }
      }

      ctx.globalAlpha = 0.95;
      for (const shp of [0, 1, 2] as const) {
        for (const [col, coords] of colouredBuckets[shp]) {
          ctx.fillStyle = col;
          ctx.beginPath();
          appendShapePath(ctx, shp, coords, r);
          ctx.fill();
        }
      }
    }

    // 2. Released pollutant parcels (concentration-scaled translucency & radius, low-to-high painter order).
    if (this.parcelCount > 0) {
      const rBase = lerpClamped(zoom, 6, 12, 1.4, 3.3);
      const tau = Math.PI * 2;
      // 17 quantized concentration bands across [MIN_VISIBLE_LOG_MGL (-4.0), 0.0] at 0.25-decade steps.
      const bandCount = 17;
      const bandCoords: number[][] = Array.from({ length: bandCount }, () => []);
      for (let i = 0; i < this.parcelCount; i++) {
        const logC = this.parcelLogC[i];
        if (logC < MIN_VISIBLE_LOG_MGL) continue;
        let x: number;
        let y: number;
        if (unrotated) {
          x = mercatorX(this.parcelLon[i], worldPx) - cx0;
          y = mercatorY(this.parcelLat[i], worldPx) - cy0;
        } else {
          const p = this.map.project([this.parcelLon[i], this.parcelLat[i]]);
          x = p.x;
          y = p.y;
        }
        if (x < -pad || x > w + pad || y < -pad || y > h + pad) continue;
        const clamped = Math.max(MIN_VISIBLE_LOG_MGL, Math.min(0, logC));
        const idx = Math.min(bandCount - 1, Math.max(0, Math.round((clamped - MIN_VISIBLE_LOG_MGL) * 4)));
        bandCoords[idx].push(x, y);
      }

      // Draw lowest-concentration trace fringes first and bright core last so high-mass cores stand out cleanly.
      for (let idx = 0; idx < bandCount; idx++) {
        const coords = bandCoords[idx];
        if (!coords.length) continue;
        const q = MIN_VISIBLE_LOG_MGL + idx * 0.25;
        const alpha = pollutantAlphaAt(q);
        if (alpha <= 0) continue;
        const rq = rBase * lerpClamped(q, MIN_VISIBLE_LOG_MGL, 0, 0.58, 1.05);
        ctx.globalAlpha = alpha;
        const col = pollutantHexAt(q, this.certainty);
        if (this.rings) {
          ctx.strokeStyle = col;
          ctx.lineWidth = lerpClamped(q, MIN_VISIBLE_LOG_MGL, 0, 0.9, 1.5);
          ctx.beginPath();
          for (let j = 0; j < coords.length; j += 2) {
            const x = coords[j], y = coords[j + 1];
            ctx.moveTo(x + rq, y);
            ctx.arc(x, y, rq, 0, tau);
          }
          ctx.stroke();
        } else {
          ctx.fillStyle = col;
          ctx.beginPath();
          for (let j = 0; j < coords.length; j += 2) {
            const x = coords[j], y = coords[j + 1];
            ctx.moveTo(x + rq, y);
            ctx.arc(x, y, rq, 0, tau);
          }
          ctx.fill();
        }
      }
    }
    ctx.globalAlpha = 1;
  }

  close(): void {
    this.map.off("move", this.onCamera);
    this.map.off("resize", this.onCamera);
    this.canvas.remove();
  }
}
