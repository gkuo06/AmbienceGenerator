import test from 'node:test';
import assert from 'node:assert/strict';
import { Delivery, deadline, mark } from '../src/assets/delivery';
import { Governor, options, pixels, resolution } from '../src/engine/graphics';
import { FrameScheduler } from '../src/engine/scheduler';

const task = {zone: 'fireside', priority: 3} as const;

test('priority, in-flight identity, dependency release and one-stream operation', async () => {
  const queue = new Delivery(1);
  const order: string[] = [];
  const surface = queue.run('finish',task,async () => order.push('finish'));
  const mesh = queue.run('chair',{...task,priority:10},async () => order.push('mesh'));
  const other = queue.run('chair',task,async () => order.push('duplicate'));
  const mount = queue.run('publish',{...task,priority:20,after:[surface,mesh]},async () => order.push('publish'));
  assert.equal(mesh,other);
  assert.equal(queue.records.get('publish')!.status,'waiting');
  await mount;
  assert.deepEqual(order,['mesh','finish','publish']);
  assert.equal(queue.records.get('publish')!.status,'ready');
  queue.dispose();
});

test('bounded concurrency, failed dependency and safe retry', async () => {
  const queue = new Delivery(2);
  let active = 0, peak = 0;
  await Promise.all(Array.from({length:7},(_,i)=>queue.run('job'+i,task,async()=>{
    peak = Math.max(++active,peak);
    await new Promise(r=>setTimeout(r,2));
    active--;
  })));
  assert.equal(peak,2);
  const missing = queue.run('missing',task,async()=>{throw Error('missing');});
  await assert.rejects(queue.run('after',{...task,after:[missing]},async()=>assert.fail()),/missing/);
  let n=0;
  assert.equal(await queue.run('missing',{...task,retries:1},async()=>{
    if (!n++) throw Error('offline');
    return 'restored';
  }),'restored');
  assert.equal(queue.records.get('missing')!.attempts,2);
  queue.dispose();
});

test('abort clears queued work, active transport and overdue decoders', async () => {
  const queue = new Delivery(1);
  const active = queue.run('active',task,signal=>deadline(signal,() => new Promise(()=>{})));
  const pending = queue.run('waiting',task,async()=>assert.fail('abandoned work'));
  const jobs = Promise.allSettled([active,pending]);
  await new Promise(r=>setTimeout(r,0));
  queue.dispose();
  assert.deepEqual((await jobs).map(x=>x.status),['rejected','rejected']);
  assert.equal(queue.records.get('waiting')!.status,'cancelled');
  await assert.rejects(deadline(new AbortController().signal,()=>new Promise(()=>{}),4),/timeout/);
  await assert.rejects(queue.run('later',task,async()=>1),/abort/i);
});

test('profiles reject inherited keys, unknown rates, and corrupt saved fields',()=>{
  assert.deepEqual(options({quality:'constructor',limit:'__proto__',rate:25}),{quality:'auto',limit:'high',rate:60});
  const stored={quality:'low',limit:'balanced',rate:24};
  assert.deepEqual(options(stored),stored);
  assert.deepEqual(options(stored,new URLSearchParams('quality=auto&rate=30&limit=ultra')),
    {quality:'auto',limit:'ultra',rate:30});
  assert.deepEqual(options(stored,new URLSearchParams('quality=bad&rate=12')),stored);
});

test('aspect, drawing buffer bounds, native resolution and DPR limits',()=>{
  for(const [w,h] of [[1280,720],[1366,768],[1440,900],[1536,864],[1920,1080],[2560,1440],[3440,1440],[1080,2400]]) {
    for(const budget of Object.values(pixels)) for(const dpr of [1,1.25,2,4]){
      const r=resolution(w,h,dpr,budget);
      assert(r.width*r.height<=budget && r.ratio<=Math.min(2,dpr));
      assert(Math.abs(r.width-w*r.ratio)<1 && Math.abs(r.height-h*r.ratio)<1);
    }
  }
  assert.deepEqual(resolution(1440,900,2,pixels.balanced),{ratio:1,width:1440,height:900});
  assert.equal(resolution(1920,1080,1,pixels.balanced).width,1517);
});

test('governor ignores stalls and startup, waits longer at a seat and recovers with headroom',()=>{
  const g=new Governor();
  let now=0;
  const feed=(ms:number,dt:number,seat:boolean,gpu?:number)=>{
    for(let i=0;i<ms;i+=dt)g.sample(now+=dt,seat,gpu);
  };
  g.configure(now,'balanced',4000000);
  feed(2200,34,false,28);
  feed(20000,16.67,false,11);
  g.sample(now+=542,false,39);
  feed(3600,33,true,21);
  g.reset(now);
  feed(13000,33,true,24);
  assert.equal(g.history.length,0);
  feed(4000,33,true,24);
  assert.equal(g.history.length,1);
  feed(10000,33,true,24);
  assert.equal(g.history.length,1);
  feed(40000,16.67,false,7);
  assert(g.budget<pixels.balanced);
  feed(40000,16.67,false,7);
  assert.equal(g.budget,pixels.balanced);
  assert.equal(g.history.length,2);
  g.configure(now,'low',2e6);
  feed(10000,33,false);
  assert(g.budget<pixels.low);
  feed(200000,16.67,false,6);
  assert.equal(g.budget,pixels.low);
});

test('hidden, suspended and resumed frames preserve simulation time across the seated options',()=>{
  for (const rate of [60,30,24] as const) {
    let elapsed=0, frames=0, walk=0;
    const loop=new FrameScheduler({environment(dt){elapsed+=dt;},player(){walk++;},render(){frames++;},ui(){}});
    loop.setSeatedRate(rate);
    for(let i=0;i<600;i++)loop.tick(i*1000/60,'seated',60,false);
    assert.equal(frames,rate*10);
    assert(Math.abs(elapsed-10)<.06);
    const before=elapsed;
    loop.setHidden(true);
    loop.tick(30000,'seated',60,false);
    loop.setHidden(false);
    loop.tick(50000,'seated',60,false);
    loop.suspend();
    loop.tick(60000,'seated',60,false);
    loop.resume();
    loop.tick(70000,'seated',60,false);
    assert.equal(elapsed,before);
    assert.equal(frames,rate*10+2);
    for(let i=0;i<60;i++)loop.tick(71000+i*1000/60,'walking',60,false);
    assert.equal(walk,60);
  }
});

test('a full miss cannot leave a 240 Hz stream alternating five and three ticks', () => {
  for (const mode of ['walking', 'seated'] as const) {
    const times: number[] = [];
    let updates = 0, moves = 0;
    const loop = new FrameScheduler({
      player() { moves++; }, environment() { updates++; }, render(t) { times.push(t); }, ui() {},
    });
    loop.tick(1000, mode, 60, false);
    // A delayed callback is half a millisecond off the returning refresh grid.
    loop.tick(1038, mode, 60, false);
    for (let i = 1; i <= 2400; i++) {
      const jitter = i % 8 < 4 ? .08 : -.08;
      loop.tick(1037.5 + i * 1000 / 240 + jitter, mode, 60, false);
    }
    assert.equal(times.length, 602);
    assert.equal(updates, times.length);
    assert.equal(moves, mode === 'walking' ? updates : 0);
    assert.ok(Math.abs(loop.time - (times.at(-1)! - 1000) / 1000) < 1e-8);
    for (let i = 2; i < times.length; i++) {
      assert.ok(Math.abs(times[i] - times[i - 1] - 1000 / 60) < 1);
    }
  }
});

test('phase recovery expires, applies once and leaves other rates and resets alone', () => {
  const frames: number[] = [];
  const s = new FrameScheduler({
    player() {}, environment() {}, render(t) { frames.push(t); }, ui() {},
  });
  const tick = (t: number) => s.tick(t, 'seated', 60, false);
  const due = 1000 / 60;
  tick(1000);
  tick(1000 + due - .7); // no missed frame
  tick(1038);
  tick(1038 + due - 1.1);
  tick(1038 + due - .7);
  tick(1038 + 2 * due - 1.4); // already used
  assert.deepEqual(frames, [1000, 1038, 1038 + due - .7]);
  tick(1200);
  for (let i = 1; i <= 8; i++) tick(1200 + i * due);
  tick(1200 + 9 * due - .7);
  assert.equal(frames.at(-1), 1200 + 8 * due);
  tick(1500);
  s.setHidden(true);
  s.setHidden(false);
  tick(1520);
  tick(1520 + due - .7);
  assert.equal(frames.at(-1), 1520);
  for (const rate of [30, 24, 15] as const) {
    s.setSeatedRate(rate);
    const base = 6000 - 100 * rate;
    tick(base - 400);
    tick(base);
    tick(base + 1000 / rate - .7);
    assert.equal(frames.at(-1), base);
    s.tick(base + 100, 'seated', 60, true);
    s.tick(base + 101, 'seated', 60, true);
    assert.deepEqual(frames.slice(-2), [base + 100, base + 101]);
  }
});

test('startup timestamps are browser performance entries',()=>{
  mark('probe');
  assert.equal(performance.getEntriesByName('cafe:probe','mark').length,1);
  performance.clearMarks('cafe:probe');
});
