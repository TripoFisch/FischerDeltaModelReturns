import { exposedBanks, type BankEdit } from "./bankEdits";
import manifest from "./bankManifest.json";

// Vite resolves the asset against the bundle, including on nested region pages.
// Only URL strings are eager. The browser fetches one file for a known packet.
const files = import.meta.glob<string>("./banks/*.json", { query: "?url", import: "default", eager: true });

export async function mappedBanks(original: Float64Array): Promise<Float64Array> {
  const matches = Object.entries(manifest).filter(([, m]) => m.edges * 4 === original.length);
  if (!matches.length) return original;
  return exposedBanks(original, async (source) => {
    const match = matches.find(([, m]) => m.source === source);
    if (!match) return;
    const [name, entry] = match;
    const url = files["./banks/" + name + ".json"];
    if (!url) return;
    const response = await fetch(url, { signal: AbortSignal.timeout(3000) });
    if (!response.ok) return;
    const edit: BankEdit = await response.json();
    // Trust only a result identity included in the tested bundle.
    if (edit.target === entry.target) return edit;
  });
}
