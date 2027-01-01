import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { ROOM } from './config';

type Point = [number, number, number];
type Shape = [number, number][];
const V = T.Vector3;
const top = .555, z = -4.12;
const lathe = (profile: Shape, segments = 64) =>
  new T.LatheGeometry(profile.map(([r,y]) => new T.Vector2(r,y)),segments);
function tube(path: Point[], radius: number, n=16) {
  return new T.TubeGeometry(new T.CatmullRomCurve3(path.map(p=>new V(...p))),n,radius,8);
}

function clothbound() {
  const canvas=document.createElement('canvas');
  canvas.width=384; canvas.height=512;
  const c=canvas.getContext('2d')!;
  c.fillStyle='#203e33'; c.fillRect(0,0,384,512);
  c.fillStyle='#ad99682d';
  for(let i=0;i<512;i+=3){c.fillRect(0,i,384,1); c.fillRect(i,0,1,512)}
  c.lineWidth=2; c.strokeStyle='#d9ac64';
  for(const s of [19,24,35]) c.strokeRect(s+10,s,374-s*2,512-s*2);
  c.fillStyle='#0c231c';c.fillRect(14,0,6,512);
  c.fillStyle='#efca88'; c.textAlign='center';
  c.font='31px Georgia, serif'; c.fillText('LES NEIGES',198,129);
  c.font='italic 21px Georgia, serif';c.fillText('de la ville',198,162);
  c.font='14px Georgia, serif'; c.fillText('L ʼ H I V E R    ·    P A R I S',198,439);
  c.translate(197,280);
  for(let i=0;i<8;i++){
    c.beginPath();c.moveTo(0,0); c.lineTo(0,79);
    for(let y=20;y<=60;y+=20){c.moveTo(-12,y+11);c.lineTo(0,y);c.lineTo(12,y+11)}
    c.stroke();c.rotate(Math.PI/4);
  }
  const texture=new T.CanvasTexture(canvas);
  texture.colorSpace=T.SRGBColorSpace;texture.name='Les neiges • green cloth';texture.flipY=false;texture.anisotropy=4;
  return texture;
}

/** Keep spans of the original parts for offline triangle tests even after draw consolidation. */
function batch(group:T.Group,name:string,properties:T.MeshStandardMaterialParameters){
  const forms:T.BufferGeometry[]=[];
  const spans:{name:string;start:number;count:number}[]=[];
  let offset=0;
  function add(id:string,g:T.BufferGeometry,color=0xffffff){
    if(!g.index)g.setIndex(Array.from({length:g.attributes.position.count},(_,i)=>i));
    const tint=new T.Color(color);
    const attr=new T.BufferAttribute(new Float32Array(3*g.attributes.position.count),3);
    for(let i=0;i<attr.count;i++)attr.setXYZ(i,tint.r,tint.g,tint.b);
    g.setAttribute('color',attr);
    spans.push({name:id,start:offset,count:g.index!.count});
    offset+=g.index!.count;
    forms.push(g);
  }
  function finish(){
    const geo=mergeGeometries(forms);
    forms.forEach(g=>g.dispose());
    const mesh=new T.Mesh(geo,new T.MeshStandardMaterial({name,vertexColors:true,...properties}));
    mesh.name=name; mesh.userData.spans=spans;
    mesh.castShadow=mesh.receiveShadow=true;
    group.add(mesh);
    return mesh;
  }
  return {add,finish};
}

function planar(g:T.BufferGeometry,w:number,d:number){
  const {uv,position:p}=g.attributes;
  for(let i=0;i<p.count;i++)uv.setXY(i,.5+p.getX(i)/w,.5+p.getZ(i)/d);
  return g;
}

function tea(group:T.Group,walnut:T.Texture,compact:boolean){
  const timber=batch(group,'Marquetry',{map:walnut,roughness:.34});
  const gilt=batch(group,'Burnished',{metalness:.79,roughness:.285,color:0xf5bf70});
  const glaze=batch(group,'Ivory',{roughness:.205,color:0xfff4df});
  const cloth=batch(group,'Binding',{roughness:.77});
  // Keep large exposed tabletop arcs at full resolution. Smaller accents
  // retain at least 32 subdivisions and their original six-sided section.
  const arcs=(radius:number)=> !compact || radius>.3 ? 72 : radius>.15 ? 56 : radius>.08 ? 40 : 32;
  const ring=(r:number,h:number,a:number,x=0,b=z)=>
    gilt.add('band',new T.TorusGeometry(r,a,6,arcs(r)).rotateX(Math.PI/2).translate(x,h,b));
  const slab=lathe([[0,.499],[.447,.499],[.458,.502],[.465,.508],[.465,.515],[.461,.52],
    [.464,.525],[.47,.53],[.47,.546],[.468,.551],[.464,.554],[.457,top],[.437,top],[0,top]],96);
  planar(slab,1.14,1.14);
  const {position:p,uv}=slab.attributes;
  for(let i=0;i<p.count;i++){
    // Flow the veneer over the eased rim without interpolating across
    // unrelated UV charts. Unroll the profile by its arc length.
    const r=Math.hypot(p.getX(i),p.getZ(i));
    if(r>.44){
      const outward=[0,.541,.53,.519,.512,.505,.499,.491,.475,.47,.466,.457][i%14];
      uv.setXY(i,.5+p.getX(i)*outward/(r*1.14),.5+p.getZ(i)*outward/(r*1.14));
    }
  }
  timber.add('table',slab.rotateY(.57).translate(0,0,z));
  ring(.464,.519,.0025);ring(.439,.555,.00082);
  const base=lathe([[0,.028],[.264,.028],[.275,.031],[.28,.036],[.28,.044],[.275,.049],
    [.266,.052],[.261,.059],[.251,.061],[.218,.064],[.16,.076],[.116,.096],[.091,.123],[.078,.15],
    [.073,.175],[.065,.182],[.062,.194],[.055,.208],[.048,.353],[.05,.377],[.066,.387],[.066,.401],
    [.074,.41],[.093,.44],[.124,.46],[.177,.477],[.249,.483],[.254,.49],[.254,.499],[0,.499]]);
  timber.add('pedestal',base.translate(0,0,z),0xbdac9e);
  for(const [r,h] of [[.279,.044],[.261,.057],[.073,.174],[.062,.193],[.066,.391],[.067,.4],[.25,.49]])ring(r,h,.003);
  timber.finish();

  // The liquid top remains at the surveyed 686 mm landmark. The foot sits inside a shallow well.
  const cx=-.23,cz=-4.15;
  glaze.add('saucer',lathe([[0,0],[.048,0],[.052,.001],[.054,.004],[.078,.008],[.095,.016],[.102,.021],
    [.102,.024],[.1,.025],[.091,.023],[.075,.017],[.061,.014],[.052,.013],[.05,.011],[0,.011]])
    .translate(cx,top,cz));
  ring(.095,.024+top,.00073,cx,cz);
  const bottom=top+.011;
  glaze.add('cup',lathe([[0,0],[.036,0],[.039,.001],[.04,.006],[.039,.01],[.042,.013],[.049,.02],[.056,.034],
    [.061,.053],[.064,.079],[.066,.121],[.067,.128],[.067,.13],[.066,.131],[.064,.131],
    [.063,.13],[.062,.113],[.06,.079],[.056,.05],[.049,.031],[.04,.021],[.03,.018],[0,.018]])
    .translate(cx,bottom,cz));
  glaze.add('handle',tube([[.062,.102,0],[.084,.107,0],[.098,.1,0],[.105,.086,0],[.1,.065,0],
    [.09,.052,0],[.071,.04,0],[.056,.035,0]],.0074,28).rotateY(-1.20).translate(cx,bottom,cz));
  ring(.0664,bottom+.125,.00085,cx,cz);
  ring(.0398,bottom+.005,.00078,cx,cz);
  glaze.finish();
  const coffee=new T.Mesh(lathe([[.0628,.0018],[.0616,.0005],[.0595,0],[0,0]]),
    new T.MeshStandardMaterial({name:'Crema',color:0x321508,roughness:.19}));
  coffee.name='Café noir';coffee.position.set(cx,.686,cz);coffee.receiveShadow=true;group.add(coffee);

  const place=(g:T.BufferGeometry)=>g.rotateY(-1.21).translate(.229,top,-4.15);
  for(const y of [.0024,.0426]){
    cloth.add('boards',place(new RoundedBoxGeometry(.212,.0048,.285,2,.002).translate(0,y,0)),0x254033);
  }
  cloth.add('back',place(new RoundedBoxGeometry(.022,.044,.285,3,.01).translate(-.101,.0225,0)),0x1b3026);
  for(let i=0;i<15;i++){
    const h=.0354/15;
    cloth.add('pages',place(new T.BoxGeometry(.19+Math.sin(i*3)*.0007,h,.271+Math.cos(i*4)*.0008)
      .translate(.005,.0048+h*(i+.5),0)),[0xe0cba4,0xeee0bd,0xc7ad83,0xdecda6][i%4]);
  }
  for(const b of [-.117,-.104,.09,.106]){
    gilt.add('spine band',place(new RoundedBoxGeometry(.023,.045,.003,2,.0013).translate(-.101,.0225,b)));
  }
  cloth.add('silk',place(new T.BoxGeometry(.012,.0009,.043).translate(.055,.021,.15)),0x8a2730);
  cloth.finish();
  const cover=new T.Mesh(planar(new T.PlaneGeometry(.207,.28).rotateX(-Math.PI/2),.207,.28),
    new T.MeshStandardMaterial({name:'Winter cloth',map:clothbound(),roughness:.7}));
  cover.name='Les neiges';place(cover.geometry.translate(0,.04514,0));cover.receiveShadow=true;group.add(cover);
  // Folding reading glasses. Lens rims and temples are separate sweeps in the same metal draw.
  const specs=(g:T.BufferGeometry)=>g.rotateY(-.98).translate(.07,top+.000606,-3.914);
  for(const side of [-1,1]){
    gilt.add('rim',specs(new T.TorusGeometry(.027,.00155,6,36).rotateX(Math.PI/2)
      .scale(1,1,.84).translate(side*.034,.006,0)));
    gilt.add('temple',specs(tube([[.061*side,.006,0],[.066*side,.004,-.006],
      [.049*side,.00145,-.006],[-.043*side,.00145,-.008],[-.061*side,.00145,-.018]]
      .map(([x,y,b])=>[x,y,b*side]),.00145,20)));
  }
  gilt.add('bridge',specs(tube([[-.007,.006,0],[0,.011,-.001],[.007,.006,0]],.0014)));
  gilt.finish();
}

export function setting(group:T.Group,wood:T.Texture,weave:T.Texture,compact=false){
  tea(group,wood,compact);
  const rug=new T.Mesh(planar(new RoundedBoxGeometry(4.93,.028,2.04,3,.012),4.93,2.04),
    new T.MeshStandardMaterial({map:weave,name:'Knot field',roughness:.98}));
  rug.name='Merino';rug.receiveShadow=true;rug.position.set(0,.014,-3.46);group.add(rug);
  // Local oak-faced stair return. Stay inside the railing envelope, including the moulding.
  const joinery=batch(group,'Stiles',{map:wood,roughness:.48});
  const s=ROOM.stairs;
  const pitch=(s.bottomZ-s.topZ)/s.count;
  for(let i=0;i<5;i++){
    const h=(s.count-3*i-2)*s.rise/s.count-.09;
    const center=s.topZ+pitch*(i*3+1.5);
    const rail=(y:number,dz:number,w:number,t:number,d:number,c:number)=>{
      const g=new RoundedBoxGeometry(w,t,d,1,.004);
      const {position:p,uv}=g.attributes;
      for(let j=0;j<p.count;j++){
        const u=p.getY(j)/2.9+.5,v=p.getZ(j)*.63+.5;
        uv.setXY(j,t>d?u:v,t>d?v:u);
      }
      joinery.add('panel',g.translate(s.minX-w/2,y,center+dz),c);
    };
    rail(h/2,0,.01,h,pitch*3,0x93999f);
    for(const side of [-1,1])rail(h/2,side*(1.5*pitch-.045),.028,h,.07,0xe7c097);
    for(const y of [.09,h-.046])rail(y,0,.032,.074,3*pitch-.157,0xe6c29e);
    for(const side of [-1,1])rail(h/2+.02,side*(1.5*pitch-.092),.022,h-.23,.022,0xcbab92);
  }
  joinery.finish();
  laurel(group);
}

// Glossy bay beside the lowest landing, with folded leaves around branching stems.
function laurel(group:T.Group){
  const plant=batch(group,'Laurus',{side:T.DoubleSide,roughness:.57});
  const x=4.91, z=-5.235;
  plant.add('urn',lathe([[0,0],[.139,0],[.146,.01],[.148,.03],[.134,.056],[.157,.129],[.174,.314],
    [.169,.331],[.171,.346],[.178,.353],[.18,.367],[.172,.374],[.156,.372],[.151,.342],[0,.34]],36).translate(x,0,z),0x483127);
  plant.add('terracotta',new T.TorusGeometry(.173,.004,6,40).rotateX(Math.PI/2).translate(x,.322,z),0xbb8744);
  plant.add('soil',new T.CylinderGeometry(.153,.151,.007,32).translate(x,.35,z),0x291915);
  const crown=new V(x,.93,z);
  plant.add('trunk',tube([[x,.32,z],[x-.04,.67,z+.01],[x,.93,z],[x-.05,1.28,z],[x-.13,1.66,z+.04]],.022),0x533523);
  const bias=(i:number)=>Math.sin(i*33.17);
  for(let i=0;i<23;i++){
    const a=i*2.4;
    const tip=new V(x-.111+.251*Math.cos(a),1.04+.042*i+.133*bias(i),z+.115+.108*Math.sin(a));
    const joint=crown.clone().lerp(tip,.52);joint.y-=.09;
    const branch=new T.CatmullRomCurve3([crown,joint,tip]);
    plant.add('stem',new T.TubeGeometry(branch,7,.0065,5),0x745732);
    for(let j=0;j<10;j++){
      const start=branch.getPoint(.26+j*.082);
      const angle=j*2.47+i;
      const forward=new V(Math.cos(angle),.72+bias(i+j)*.77,Math.sin(angle));
      const lateral=new V(-Math.sin(angle),0,Math.cos(angle));
      const blade=new T.PlaneGeometry(1,1,2,5);
      const p=blade.attributes.position;
      const length=.155+.049*bias(i*15+j);
      for(let b=0;b<p.count;b++){
        const t=.5-p.getY(b), f=p.getX(b)*2;
        const v=start.clone().addScaledVector(forward,length*t).addScaledVector(lateral,.045*Math.sin(t*3.14)*f);
        v.y-=t*t*.09+.016*Math.abs(f)*Math.sin(t*3.14);
        p.setXYZ(b,v.x,v.y,v.z);
      }
      blade.computeVertexNormals();
      plant.add('leaf',blade,[0x697539,0x495428,0x7a8538,0x384422,0x485a2e,0x536133][(i*7+j)%6]);
    }
  }
  plant.finish();
}
