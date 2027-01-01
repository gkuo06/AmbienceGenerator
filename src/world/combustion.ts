import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { lighting } from './lighting';

// Low-frequency plume envelope and a faster upward transported field. Every cross-section
// has a different phase. Draw back-to-front in one transparent batch, depth tested by logs.
const noise=`
  float hash(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.11369,.13787));
    a+=dot(a,a.yzx+19.19);
    return fract((a.x+a.y)*a.z);
  }
  float field(vec2 p){
    vec2 u=fract(p);u=u*u*(3.-2.*u);vec2 c=floor(p);
    return mix(mix(hash(c),hash(c+vec2(1,0)),u.x),mix(hash(c+vec2(0,1)),hash(c+1.),u.x),u.y);
  }
`;
const flameShader=`
  varying vec2 st;
  varying float layer;
  uniform float seconds;
  uniform float glow;
  ${noise}
  void main(){
    float h=st.y, x=st.x;
    float time=seconds*(1.+layer*.065);
    float seed=layer*19.81;
    vec2 stream=vec2(x*7.+seed,h*4.-time*2.);
    float smoke=field(stream);
    float detail=field(stream*2.6+vec2(3.,-time));
    float warp=.58*(smoke-.5)+.19*(detail-.5)+.33*sin(h*8.-time*2.7+seed+x*6.);
    float jet=(x-.5)*(4.66+layer*1.02)+seed+.095*sin(time*.79)+(.30+h)*warp;
    float foot=1.-abs(fract(jet)-.5)*2.;
    foot*=foot;
    float tongues=field(vec2(x*16.+seed+warp,h*3.1-time*2.88));
    float center=max(0.,1.-abs(x-.5)*2.);
    float crown=field(vec2(floor(jet)+seed,time*.89));
    float roll=field(vec2(x*9.3+seed,h*6.-time*3.8));
    float reach=clamp(.15+.41*center+.44*crown,0.,1.);
    float heat=foot*.52+.085+.23*roll+.21*tongues+.19*detail-.864*h/(reach*glow)-.054*layer;
    float flick=smoothstep(.04,.17,heat);
    float feather=smoothstep(.0,.27,heat+.17);
    float fade=smoothstep(.0,.115,h)*(1.-smoothstep(.83,.995,h))*smoothstep(.0,.16,center);
    vec3 colour=mix(vec3(1.15,.04,.001),vec3(3.1,.49,.018),smoothstep(.04,.29,heat));
    colour=mix(colour,vec3(6.2,2.79,.41),smoothstep(.21,.48,heat)*smoothstep(.02,.3,h));
    float alpha=fade*(.19*feather+.81*flick)*(.97-.14*layer);
    gl_FragColor=vec4(colour,alpha);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

export function combustion(group:T.Group,lights:ReturnType<typeof lighting>,pulse:{value:number},still:boolean){
  const seconds={value:3.1};
  const layers=[[-5.705,1.45,1.105],[-5.49,1.28,1.045],[-5.30,1.23,.64]].map(([depth,w,h],i)=>{
    const g=new T.PlaneGeometry(w,h,12,1);
    const p=g.attributes.position;
    const f=new T.BufferAttribute(new Float32Array(p.count),1);
    for(let j=0;j<p.count;j++){
      p.setZ(j,depth+.042*Math.cos(p.getX(j)*12+i*1.77));
      f.setX(j,i);
    }
    g.setAttribute('sheet',f);
    return g.translate(0,.282+h/2,0);
  });
  const flame=new T.Mesh(mergeGeometries(layers),new T.ShaderMaterial({
    name:'Convection',uniforms:{seconds,glow:pulse},transparent:true,side:T.DoubleSide,forceSinglePass:true,depthWrite:false,
    vertexShader:`varying vec2 st;varying float layer;attribute float sheet;
      void main(){st=uv;layer=sheet;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:flameShader
  }));
  layers.forEach(g=>g.dispose());
  flame.name='Convection';
  const steam=new T.Mesh(new T.PlaneGeometry(.128,.182),new T.ShaderMaterial({
    name:'Vapour',uniforms:{seconds},depthWrite:false,transparent:true,
    vertexShader:`varying vec2 st;void main(){
      st=uv;vec4 v=modelViewMatrix*vec4(0.,position.y,0.,1.);
      v.x+=position.x;gl_Position=projectionMatrix*v;
    }`,
    fragmentShader:`varying vec2 st;uniform float seconds;
      ${noise}
      void main(){
        float y=st.y;
        vec2 v=vec2(st.x*4.,y*3.5-seconds*1.23);
        float x=st.x-.48+.14*sin(8.*y-seconds*1.8)+.32*(field(v)-.5);
        float density=exp(-x*x*68.)+.55*exp(-pow(abs(x+.16),2.)*103.);
        float a=density*(.055+.097*field(v*1.5))*smoothstep(0.,.1,y)*(1.-smoothstep(.24,1.,y));
        gl_FragColor=vec4(.95,.87,.81,a);
        #include <colorspace_fragment>
      }`
  }));
  steam.name='Vapour';steam.position.set(-.23,.782,-4.15);steam.renderOrder=1;
  group.add(flame,steam);
  lights.fire.flames.forEach(m=>m.visible=false);
  function update(dt:number,reduced:boolean) {
    steam.visible=!still&&!reduced;
    if(steam.visible)seconds.value+=Math.min(.1,Math.max(0,dt));
    const t=seconds.value;
    pulse.value=1+.048*Math.sin(3.5*t)+.027*Math.sin(7.43*t+.9)+.025*Math.sin(2.03*t);
    lights.fireLight.intensity=2.72*pulse.value;
    lights.fireLight.color.setRGB(1,.324,.078);
  }
  update(0,still);
  return {update,seconds};
}
