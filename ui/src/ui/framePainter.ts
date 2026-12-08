// Display-only invalidation: a zoom or newly loaded geometry can redraw the
// current frame even while playback is paused. It never requests a model step.
export class FramePainter<T> {
  private current: T | undefined;
  private pending: number | undefined;
  private draw: (frame: T) => void;
  private schedule: (callback: FrameRequestCallback) => number;
  private cancel: (id: number) => void;

  constructor(
    draw: (frame: T) => void,
    schedule: (callback: FrameRequestCallback) => number = (callback) => requestAnimationFrame(callback),
    cancel: (id: number) => void = (id) => cancelAnimationFrame(id),
  ) {
    this.draw = draw;
    this.schedule = schedule;
    this.cancel = cancel;
  }

  set(frame: T): void {
    this.cancelPending();
    this.current = frame;
    this.draw(frame);
  }

  refresh(): void {
    if (this.current === undefined || this.pending !== undefined) return;
    this.pending = this.schedule(() => {
      this.pending = undefined;
      if (this.current !== undefined) this.draw(this.current);
    });
  }

  private cancelPending(): void {
    if (this.pending !== undefined) this.cancel(this.pending);
    this.pending = undefined;
  }

  close(): void {
    this.cancelPending();
    this.current = undefined;
  }
}
