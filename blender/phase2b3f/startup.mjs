/** Diagnostic page hooks only. Never read pixels or force WebGL completion for timings. */
export function observeStartup() {
  const clock=()=>+performance.now().toFixed(2);
  const startup=window.bootProbe={start:performance.timeOrigin,operations:{},long:[],calls:[],draws:[],marks:{}};
  new PerformanceObserver(list=>startup.long.push(...list.getEntries().map(e=>[e.startTime,e.duration])))
    .observe({type:'longtask',buffered:true});
  const wrap=(prototype,name)=>{
    const fn=prototype[name];
    prototype[name]=function(...args){
      if (startup.end) return fn.apply(this,args);
      const at=performance.now();
      const result=fn.apply(this,args);
      if(name==='getContext' && args[0]!=='webgl2')return result;
      const ms=performance.now()-at;
      const op=startup.operations[name]??={count:0,first:at,ms:0,worst:0};
      op.count++;op.ms+=ms;op.worst=Math.max(op.worst,ms);op.last=clock();
      if(ms>=4)startup.calls.push([name,at,ms]);
      return result;
    };
  };
  wrap(HTMLCanvasElement.prototype,'getContext');
  for(const name of ['createShader','compileShader','linkProgram','useProgram','getProgramParameter',
    'getShaderInfoLog','getProgramInfoLog','getUniformLocation','getActiveUniform','getShaderParameter','getParameter','getExtension',
    'texImage2D','texSubImage2D','texStorage2D','compressedTexSubImage2D','bufferData',
    'generateMipmap','drawArrays','drawElements','drawElementsInstanced','drawArraysInstanced','bindFramebuffer'])
    wrap(WebGL2RenderingContext.prototype,name);
  let last=-1,waiting=false,ready=false,anchor=-1;
  function check(){
    const w=window.__cafe;
    if(document.querySelector('#welcome')?.offsetWidth) startup.marks.welcome??=clock();
    if (w) {
      startup.marks.api??=clock();
      if(!waiting){
        waiting=true;
        w.assetsReady().then(()=>{startup.marks.ready=clock();anchor=w.stats().draws;ready=true});
      }
      const n=w.stats().draws;
      if(n>0 && n!==last){
        last=n;
        startup.marks.first??=clock();
        if(startup.draws.length<5)startup.draws.push([n,clock()]);
        if(ready && n>anchor && !document.querySelector('#explore').disabled){
          startup.end=clock();
          return;
        }
      }
    }
    requestAnimationFrame(check);
  }
  requestAnimationFrame(check);
}

export function startupReport() {
  const entries=type=>performance.getEntriesByType(type);
  const nav=entries('navigation')[0];
  const resources=[nav,...entries('resource')].filter(r=>r.name.startsWith(location.origin)).map(r=>({
    path:new URL(r.name).pathname,begin:r.startTime,first:r.responseStart,end:r.responseEnd,
    body:r.encodedBodySize,received:r.transferSize,decoded:r.decodedBodySize}));
  const marks=Object.fromEntries(entries('mark').map(m=>[m.name,m.startTime]));
  const early=marks['cafe:interactive']??marks['cafe:complete']??window.bootProbe.end;
  const sum=(k,limit=Infinity)=>resources.reduce((n,r)=>n+(r.begin<limit?r[k]:0),0);
  const gl=document.querySelector('#world').getContext('webgl2');
  return {...window.bootProbe,marks:{...window.bootProbe.marks,...marks},
    resources,nav:nav.toJSON(),paint:entries('paint').map(p=>[p.name,p.startTime]),
    gpu:window.__world.snapshot().gpu,parallel:!!gl.getExtension('KHR_parallel_shader_compile'),
    total:sum('body'),essential:sum('body',early),received:sum('received'),early,
    state:window.__world.hearth().state,profile:window.__world.runtime?.()};
}
