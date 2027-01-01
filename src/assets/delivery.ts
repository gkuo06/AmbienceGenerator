export type Zone = 'entrance' | 'espresso' | 'windows' | 'fireside' | 'mezzanine' | 'library';
type Status = 'waiting' | 'queued' | 'loading' | 'ready' | 'failed' | 'cancelled';
type Task = {
  zone: Zone;
  priority: number;
  after?: Promise<unknown>[];
  retries?: number;
};
type RecordRow = Pick<Task, 'zone' | 'priority'> & {
  status: Status; attempts: number; start?: number; end?: number; error?: string;
};

export function mark(stage: string) { performance.mark('cafe:' + stage); }

/** Bounded, per-world queue. Dependencies never hold a worker while waiting.
 * A key identifies a single immutable payload. The owning library allocates and
 * disposes GPU objects. Failed keys are evicted so another caller can retry. */
export class Delivery {
  private controller = new AbortController();
  private jobs = new Map<string, Promise<unknown>>();
  private pending: { priority: number; start(): void; cancel(): void }[] = [];
  private active = 0;
  readonly records = new Map<string, RecordRow>();
  constructor(private limit = 4) {
    if (!Number.isInteger(limit) || limit < 1) throw new RangeError('Invalid stream count');
  }
  get signal() { return this.controller.signal; }

  run<T>(key: string, task: Task, load: (signal: AbortSignal) => Promise<T>): Promise<T> {
    if (this.signal.aborted) return Promise.reject(this.signal.reason);
    const known = this.jobs.get(key);
    if (known) return known as Promise<T>;
    const row: RecordRow = { zone: task.zone, priority: task.priority, status: 'waiting', attempts: 0 };
    this.records.set(key, row);
    const work = Promise.all(task.after ?? []).then(() => new Promise<T>((resolve, reject) => {
      this.signal.throwIfAborted();
      row.status = 'queued';
      const start = async () => {
        row.status = 'loading';
        row.start = performance.now();
        try {
          for (;;) {
            try {
              this.signal.throwIfAborted();
              row.attempts++;
              const value = await load(this.signal);
              this.signal.throwIfAborted();
              row.status = 'ready';
              resolve(value);
              break;
            } catch (err) {
              if (this.signal.aborted || row.attempts > (task.retries ?? 0)) throw err;
            }
          }
        } catch (err) { reject(err); }
        finally { this.active--; this.pump(); }
      };
      this.pending.push({ priority: task.priority, start, cancel: () => reject(this.signal.reason) });
      queueMicrotask(() => this.pump());
    })).catch(error => {
      row.status = this.signal.aborted ? 'cancelled' : 'failed';
      row.error = String(error);
      this.jobs.delete(key);
      throw error;
    }).finally(() => { row.end = performance.now(); });
    this.jobs.set(key, work);
    return work;
  }

  private pump() {
    this.pending.sort((a,b) => b.priority - a.priority);
    while (!this.signal.aborted && this.active < this.limit && this.pending.length) {
      this.active++;
      this.pending.shift()!.start();
    }
  }

  forget(key: string) { this.jobs.delete(key); }
  dispose() {
    this.controller.abort();
    this.pending.splice(0).forEach(job => job.cancel());
    this.jobs.clear();
  }
}

/** Cancel the transport on timeout. Keep a bound on decoders that can become
 * unavailable during device loss. A late GPU resource still belongs to its owner. */
export async function deadline<T>(parent: AbortSignal, work: (signal: AbortSignal) => Promise<T>, ms = 30000) {
  parent.throwIfAborted();
  const timer = new AbortController();
  const stop = () => timer.abort(parent.reason);
  parent.addEventListener('abort', stop, { once: true });
  const timeout = setTimeout(() => timer.abort(new Error('Resource timeout')), ms);
  try {
    const failed = new Promise<never>((_, reject) =>
      timer.signal.addEventListener('abort', () => reject(timer.signal.reason), { once: true }));
    return await Promise.race([work(timer.signal), failed]);
  } finally {
    clearTimeout(timeout);
    parent.removeEventListener('abort', stop);
  }
}
