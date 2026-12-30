/** Each edit is bound to both the original browser packet and the exact
 * offline union. An older cycle keeps its own conservative banks. */
export type BankEdit = { source: string; target: string; remove: number[]; insert: number[] };

async function digest(data: Float64Array): Promise<string> {
  const bytes = new Uint8Array(data.buffer as ArrayBuffer, data.byteOffset, data.byteLength);
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(hash), x => x.toString(16).padStart(2, "0")).join("");
}

/** Keep the first four edges, which are the declared map coverage. */
export async function exposedBanks(
  original: Float64Array,
  lookup: (source: string) => Promise<BankEdit | undefined>,
): Promise<Float64Array> {
  if (!original.length || !globalThis.crypto?.subtle) return original;
  try {
    const key = await digest(original);
    const patch = await lookup(key);
    if (!patch || patch.source !== key) return original;
    const { remove, insert } = patch;
    if (remove.length % 2 || insert.length % 4 || !insert.every(Number.isFinite)) return original;
    const output = new Float64Array(original.length + insert.length);
    let cursor = 0, used = 0;
    for (let i = 0; i < remove.length; i += 2) {
      const lo = remove[i], hi = remove[i + 1];
      if (!Number.isInteger(lo) || !Number.isInteger(hi) || lo < 4 || lo < cursor ||
          hi <= lo || hi * 4 > original.length) return original;
      output.set(original.subarray(cursor * 4, lo * 4), used);
      used += (lo - cursor) * 4;
      cursor = hi;
    }
    output.set(original.subarray(cursor * 4), used);
    used += original.length - cursor * 4;
    output.set(insert, used);
    const result = output.subarray(0, used + insert.length);
    return await digest(result) === patch.target ? result : original;
  } catch {
    // A missing or corrupt optional asset must never disable bank checks.
    return original;
  }
}
