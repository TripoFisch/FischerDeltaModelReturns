import stations from "./stations.json" with { type: "json" };
/** Separate, clock-checked archive of published tidal-network fields. */
export const descriptions: Record<string, { provider: string; text: string }> = stations.tidal;
export const tidalRegions = new Set(Object.keys(descriptions));
export type Lead = "short" | "medium" | "long" | "next_day" | "recovered";
export interface TidalBand {
  n: number;
  days: number;
  rmse: number;
  versions: {
    version: { release?: string; code?: string; region?: string; calibration?: string };
    first: number;
    last: number;
    n: number;
    rmse: number;
  }[];
  latest: {
    target: number;
    forecast: number;
    reading: number;
    published: number;
    proof: "receipt" | "current" | "recovered";
    cycle: string;
  };
}
interface Station {
  name: string;
  site: string;
  measure: "flow" | "level" | "change";
  role: "regional" | "boundary" | "independent";
  scores: Record<Lead, TidalBand | null>;
}
export interface TidalReport {
  schema: number;
  generated: number;
  region: string;
  window_days: number;
  stations: Station[];
}

export function validTidal(file: TidalReport | null, region: string): file is TidalReport {
  return !!file && file.schema === 1 && file.region === region && tidalRegions.has(region) && Number.isFinite(file.generated)
    && Array.isArray(file.stations) && file.stations.length > 0 && file.stations.every(s => s?.name && s.scores &&
      (["short","medium","long","next_day","recovered"] as Lead[]).every(key => {
        const b = s.scores[key];
        if (b === null) return true;
        const x = b?.latest;
        return b?.n > 0 && Array.isArray(b.versions) && b.versions.every(item=>item?.version && Number.isFinite(item.rmse) && Number.isFinite(item.first) && Number.isFinite(item.last)) && b.rmse >= 0 && Number.isFinite(b.rmse) && !!x &&
          [x.forecast,x.reading,x.published,x.target].every(Number.isFinite)
          && x.published < x.target && x.target <= file.generated && (x.proof === "recovered") === (key === "recovered");
      }));
}
