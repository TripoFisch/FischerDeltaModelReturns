// The app's colours for the map's symbols, read from the shared palette
// (ui/public/palette.css, loaded first by main.ts), so the map and every
// page take them from one place. Display only.

/** A palette colour by its CSS variable, as the page has it. */
export function paletteColour(name: string): string {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  if (!v) throw new Error(`palette.css has no ${name}`);
  return v;
}
