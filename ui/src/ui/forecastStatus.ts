import text from "../../../text/en.json" with { type: "json" };
import type { Index } from "../compute-interface/format";

// The regional clock can advance while a scheduled offshore run stays behind.
// Show the linked cycle's own timestamp. Never echo diagnostic messages or paths.
function offshoreTime(value?: string): string | null {
  if (!value || !/^\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?Z$/.test(value)) return null;
  const date = new Date(value);
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 16) !== value.slice(0, 16)) return null;
  return value.slice(0, 10) + " " + value.slice(11, 16) + " UTC";
}

export function forecastStatus(index: Pick<Index, "status" | "problems" | "reaches">): string {
  if (index.status !== "degraded") return "";
  const steps = index.problems?.map(p => p.step) ?? [];
  if (steps.includes("linked reach sea") || steps.includes("sea")) {
    const sea = index.reaches.find(r => r.id === "sea");
    if (!sea) return text.forecast_sea_missing;
    const date = offshoreTime(sea.now);
    return date ? text.forecast_sea_time.replace("{time}", date)
      : text.forecast_sea_unknown;
  }
  return text.forecast_degraded;
}
