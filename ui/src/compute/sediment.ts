import type { ReachEntry } from "../compute-interface/format";

/** Suspended concentration supports the sediment layer on its own. A map
 * release also needs exchange with the bed and a width to compute depth.
 * Pools lack a channel width. Leave native suspension-only trials available. */
export function bedCoefficient(
  reach: Pick<ReachEntry, "quality_fields" | "sediment"> | undefined,
  width: number | undefined,
  kd: number | null,
): number | null {
  const ws = reach?.sediment?.settling_velocity_m_s;
  if (!kd || !Number.isFinite(kd) || kd <= 0 || !ws || !Number.isFinite(ws) || ws <= 0) return null;
  if (!width || !Number.isFinite(width) || width <= 0) return null;
  return ["ssc", "bed_mud", "erosion"].every((f) => reach?.quality_fields?.includes(f)) ? kd : null;
}

/** One substance can be released in several places before the user clears it.
 * Eligibility does not imply any mass bound at a particular concentration. */
export function bindingReport(coefficient: number | null, releases: { kd?: number | null }[]) {
  const eligible = releases.filter((r) => r.kd != null).length;
  return {
    kd: eligible ? coefficient : null,
    withoutBed: coefficient !== null && eligible < releases.length,
  };
}
