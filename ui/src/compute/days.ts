// Day files, a day at a time (#133), held only about the time shown (#182).
//
// A cycle publishes about 29 days of every reach: some 118 MB for the
// Bay-Delta's flow alone (29 Nov 2026), all fetched before the Bay showed.
// The map needs only the days about the time shown. Each kind of day file of
// each reach is fetched a day at a time: the days about the time shown first,
// then those just ahead as the time moves. Every day is fetched only where what
// is shown needs them all: net flow (the tide filtered out over every day held)
// and the level less its mean over the days held; and back to the start of any
// release, which is replayed from its start.
//
// Each day is held twice: its file as fetched here, and the engine's own copy
// read from it (as f32, about twice the file). Before #182 the viewer let go
// of neither while playing: a play through the whole window held every day of
// every reach. Now the files are held only in a window about the time shown
// (`held`: WINDOW_S either side, and back to the earliest release's start),
// and fetched again when the time comes back to them; the engines' copies only
// from just before the time shown, the days the engines still run through.
//
// No engine is imported here, so the window can be tested on its own
// (days.test.ts).

export const DAY = 86_400;
export const SHOWN_S = 6 * 3600; // s: the days fetched before the time shown is drawn reach this far past it (FDMR's choice)
export const BEHIND_S = 3 * 3600; // s: days fetched ahead of need from this far before the time shown (FDMR's choice)
export const AHEAD_S = 36 * 3600; // s: to this far past it: a day and a half ahead of playing (FDMR's choice)
export const WINDOW_S = 3 * 86_400; // s: the day files held either side of the time shown, three days; fetched again when the time comes back to them (#182, FDMR's choice)

const epoch = (iso: string) => Date.parse(iso.endsWith("Z") ? iso : iso + "Z") / 1000;
/** A day file's day (UTC, as published: `YYYY-MM-DD`) and its start, s. */
export const dayName = (t: number) => new Date(Math.floor(t / DAY) * DAY * 1000).toISOString().slice(0, 10);
export const dayStart = (d: string) => epoch(`${d}T00:00Z`);

/** The span of days held at time t, s: WINDOW_S either side of it, and back
 * to just before `replay`, the earliest release's start (each release is
 * replayed from its start, so its days stay until it is cleared). */
export const held = (t: number, replay: number): [number, number] => [Math.min(t - WINDOW_S, replay - BEHIND_S), t + WINDOW_S];

/** A day file's bytes, or null where the server does not have it. */
const bytes = async (url: string): Promise<Uint8Array | null> => {
  const r = await fetch(url);
  return r.ok ? new Uint8Array(await r.arrayBuffer()) : null;
};

/** Every reach's day files, of every kind made so far. */
export const stores: DayFiles[] = [];

/** One kind of day file of one reach, fetched a day at a time (#133). */
export class DayFiles {
  /** The days published. */
  readonly names: string[];
  /** Flow that net flow filters. */
  readonly tidal: boolean;
  /** Flow (not water quality): the level less its mean needs every day of it. */
  readonly flow: boolean;
  private readonly url: (day: string) => string;
  private readonly into: (b: Uint8Array) => void;
  private readonly get: (url: string) => Promise<Uint8Array | null>;
  private readonly held = new Map<string, Uint8Array>();
  private readonly pending = new Map<string, Promise<void>>();
  /** Days the server does not have: nothing to wait for. */
  private readonly missing = new Set<string>();
  private readonly named: Set<string>;
  private readonly last: number;

  /** `names`: the days published; `url`: a day's file; `into`: give a day's bytes to the engine
   * running now (fresh engines are given `all()`); `tidal`: flow that net flow filters;
   * `get`: how a file is fetched. */
  constructor(
    names: string[],
    url: (day: string) => string,
    into: (b: Uint8Array) => void,
    tidal = false,
    flow = true,
    get: (url: string) => Promise<Uint8Array | null> = bytes,
  ) {
    this.names = names;
    this.url = url;
    this.into = into;
    this.tidal = tidal;
    this.flow = flow;
    this.get = get;
    this.named = new Set(names);
    this.last = names.length ? Math.max(...names.map(dayStart)) : -Infinity;
    stores.push(this);
  }

  /** The days held, in time order, those ending after `from` (s): what fresh engines are given. */
  all(from = -Infinity): Uint8Array[] {
    return this.names.flatMap((d) => (this.held.has(d) && dayStart(d) + DAY > from ? [this.held.get(d)!] : []));
  }

  /** The days held, by name, in time order. */
  days(): string[] {
    return this.names.filter((d) => this.held.has(d));
  }

  /** Fetch the days over [from, to] not held yet; each goes to the engine as it comes, but
   * where not `give`: only days the engine running now has passed, held for fresh engines. */
  want(from: number, to: number, give = true): Promise<void> {
    return this.fetch(this.names.filter((d) => dayStart(d) <= to && dayStart(d) + DAY > from), give);
  }

  /** A named day may still be absent on the server. Do not display stale fields in its place. */
  hasAt(t: number): boolean {
    return this.held.has(dayName(t));
  }

  /** Fetch every day. */
  wantAll(): Promise<void> {
    return this.fetch(this.names, true);
  }

  private fetch(ds: string[], give: boolean): Promise<void> {
    const waits = ds.filter((d) => !this.held.has(d) && !this.missing.has(d)).map((d) => this.pending.get(d) ?? this.start(d, give));
    return Promise.all(waits).then(() => undefined);
  }

  private start(d: string, give: boolean): Promise<void> {
    const p = this.get(this.url(d)).then(
      (b) => {
        this.pending.delete(d);
        if (!b) {
          this.missing.add(d);
          return;
        }
        this.held.set(d, b);
        if (!give) return;
        try {
          this.into(b);
        } catch (e) {
          console.warn(`${this.url(d)} not loaded:`, e);
        }
      },
      (e) => {
        // Not held, so asked for again the next time it is wanted.
        this.pending.delete(d);
        console.warn(`${this.url(d)} not fetched:`, e);
      },
    );
    this.pending.set(d, p);
    return p;
  }

  /** Where the days held from time t on first stop: the start of the first day
   * published and not held, s; Infinity past the last day published. */
  heldFrom(t: number): number {
    for (let d = Math.floor(t / DAY) * DAY; d <= this.last; d += DAY) {
      const name = dayName(d);
      if (this.named.has(name) && !this.held.has(name) && !this.missing.has(name)) return d;
    }
    return Infinity;
  }

  /** Let go of the days wholly outside [from, to]: they are fetched again when wanted. */
  keep(from: number, to: number): void {
    for (const d of [...this.held.keys()]) if (dayStart(d) > to || dayStart(d) + DAY <= from) this.held.delete(d);
  }
}
