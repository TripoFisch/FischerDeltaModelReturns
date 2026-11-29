// The on-screen words that belong to one region (#155): what each layer shows
// there, for its legend (regions/<id>/text/en.json, beside the region's other
// data). The app's own words stay in text/en.json. A region with no word for
// something shows none, never another region's.

const files = import.meta.glob<Record<string, string>>("../../../regions/*/text/en.json", { eager: true, import: "default" });
const byRegion = new Map(Object.entries(files).map(([path, words]) => [path.split("/").at(-3)!, words]));

/** A region's own word by key, or null where it has none. */
export const regionWord = (region: string, key: string): string | null => byRegion.get(region)?.[key] ?? null;
