/** Isolated stationary control. No changes to the application, frame cap or normal trial recorder. */
export async function record(page, ms){
  await page.evaluate(ms=>{
    // One typed array avoids allocating a ticket for each refresh.
    const data=new Float64Array(Math.ceil((ms+30000)*.6)*3);
    let next=0, handle;
    const watch=timestamp=>{
      data[next++]=timestamp;
      data[next++]=window.__cafe.stats().draws;
      data[next++]=performance.now();
      handle=requestAnimationFrame(watch);
    };
    handle=requestAnimationFrame(watch);
    window.finishCadence=()=>{
      cancelAnimationFrame(handle);
      delete window.finishCadence;
      if(next>data.length)throw new Error('Cadence buffer exhausted');
      return Array.from(data.subarray(0,next));
    };
  },ms);
  return async b=>{
    const data=await page.evaluate(()=>window.finishCadence());
    const begin=b.gaps.firstTimestamp;
    const end=begin+b.elapsedMs;
    const frames=[], intervals=[], histogram={};
    let previous, misses=0, callbacks=0;
    for(let i=0;i<data.length;i+=3){
      if(data[i]<begin-0.01 || data[i]>end+0.01)continue;
      callbacks++;
      if(i>0&&data[i]-data[i-3]>6.25)misses++;
      if(i>0&&data[i+1]===data[i-2])continue;
      frames.push(data[i]);
      if(previous!==undefined){
        const gap=data[i]-previous;
        intervals.push(gap);
        const key=gap.toFixed(1);
        histogram[key]=(histogram[key]??0)+1;
      }
      previous=data[i];
    }
    // On this panel an uninterrupted 60 Hz cadence is four 240 Hz periods.
    const long=intervals.filter(x=>x>20).length;
    return {columns:['rAF timestamp ms','draw counter','callback clock ms'],data,
      summary:{first:frames[0],last:frames.at(-1),intervals:intervals.length,
        callbacks,callbackGapsOver6_25:misses,over20:long,over33:intervals.filter(x=>x>33.3).length,
        nearFive240HzTicks:intervals.filter(x=>Math.abs(x-5000/240)<.25).length,
        nearThree240HzTicks:intervals.filter(x=>Math.abs(x-3000/240)<.25).length,
        fiveThenThree:intervals.filter((x,i)=>Math.abs(x-5000/240)<.25&&Math.abs(intervals[i+1]-3000/240)<.25).length,
        histogram}};
  };
}
