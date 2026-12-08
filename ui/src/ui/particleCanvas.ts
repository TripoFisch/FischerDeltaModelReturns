// Direct high-DPI 2D canvas particle renderer: drawing only (specification 8.4).
// Eliminates per-frame GeoJSON object allocation, worker structured-cloning, and
// MapLibre geojson-vt quadtree re-tiling while preserving identical colours,
// zoom-scaled radii, speed-based plain-water opacity, and ring/fill plume styles.

import type { Map as MapLibreMap } from "maplibre-gl";

const DEG2RAD = Math.PI / 180;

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

export interface ParticleSink {
  beginFrame(certainty: number, rings: boolean, ringStroke: string): void;
  pushFlow(lon: number, lat: number, speed: number, col: string | undefined): void;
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

  pushFlow(lon: number, lat: number, speed: number, col: string | undefined): void {
    const i = this.flowCount;
    if (i >= this.flowLon.length) {
      const next = this.flowLon.length * 2;
      const nLon = new Float64Array(next);
      const nLat = new Float64Array(next);
      const nSpd = new Float32Array(next);
      nLon.set(this.flowLon);
      nLat.set(this.flowLat);
      nSpd.set(this.flowSpeed);
      this.flowLon = nLon;
      this.flowLat = nLat;
      this.flowSpeed = nSpd;
      this.flowCol.length = next;
    }
    this.flowLon[i] = lon;
    this.flowLat[i] = lat;
    this.flowSpeed[i] = speed;
    this.flowCol[i] = col;
    this.flowCount = i + 1;
  }

  pushParcel(lon: number, lat: number, logMgL: number): void {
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

    // 1. Ambient flow particles: batch by style string to minimize state switches.
    if (this.flowCount > 0) {
      const r = lerpClamped(zoom, 6, 12, 0.8, 2.5);
      const tau = Math.PI * 2;
      const colouredBuckets = new globalThis.Map<string, number[]>();
      // Quantize plain-water speed alpha into 8 buckets so 15k plain dots take <=8 draw calls.
      const plainBuckets: number[][] = Array.from({ length: 8 }, () => []);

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
        const col = this.flowCol[i];
        if (col !== undefined) {
          let arr = colouredBuckets.get(col);
          if (!arr) {
            arr = [];
            colouredBuckets.set(col, arr);
          }
          arr.push(x, y);
        } else {
          const s = this.flowSpeed[i];
          const frac = Number.isFinite(s) ? Math.max(0, Math.min(1, s / 1.5)) : 0;
          const b = Math.min(7, Math.floor(frac * 7.999));
          plainBuckets[b].push(x, y);
        }
      }

      ctx.fillStyle = this.plainColor;
      for (let b = 0; b < 8; b++) {
        const coords = plainBuckets[b];
        if (!coords.length) continue;
        ctx.globalAlpha = 0.35 + (0.55 * (b + 0.5)) / 8;
        ctx.beginPath();
        for (let j = 0; j < coords.length; j += 2) {
          const x = coords[j], y = coords[j + 1];
          ctx.moveTo(x + r, y);
          ctx.arc(x, y, r, 0, tau);
        }
        ctx.fill();
      }

      if (colouredBuckets.size > 0) {
        ctx.globalAlpha = 0.95;
        for (const [col, coords] of colouredBuckets) {
          ctx.fillStyle = col;
          ctx.beginPath();
          for (let j = 0; j < coords.length; j += 2) {
            const x = coords[j], y = coords[j + 1];
            ctx.moveTo(x + r, y);
            ctx.arc(x, y, r, 0, tau);
          }
          ctx.fill();
        }
      }
    }

    // 2. Released pollutant parcels (on top of ambient flow particles).
    if (this.parcelCount > 0) {
      const r = lerpClamped(zoom, 6, 12, 1.6, 4.0);
      const tau = Math.PI * 2;
      ctx.globalAlpha = 0.9;
      if (this.rings) {
        ctx.strokeStyle = this.ringStroke;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        for (let i = 0; i < this.parcelCount; i++) {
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
          ctx.moveTo(x + r, y);
          ctx.arc(x, y, r, 0, tau);
        }
        ctx.stroke();
      } else {
        // Quantize log10(mg/L) across [-6, 0] into 24 colour bands for fast batched fills.
        const bands = new globalThis.Map<string, number[]>();
        for (let i = 0; i < this.parcelCount; i++) {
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
          const q = Math.round(Math.max(-6, Math.min(0, this.parcelLogC[i])) * 4) / 4;
          const col = pollutantHexAt(q, this.certainty);
          let arr = bands.get(col);
          if (!arr) {
            arr = [];
            bands.set(col, arr);
          }
          arr.push(x, y);
        }
        for (const [col, coords] of bands) {
          ctx.fillStyle = col;
          ctx.beginPath();
          for (let j = 0; j < coords.length; j += 2) {
            const x = coords[j], y = coords[j + 1];
            ctx.moveTo(x + r, y);
            ctx.arc(x, y, r, 0, tau);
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
