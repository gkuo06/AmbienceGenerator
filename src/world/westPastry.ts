import * as T from 'three';
import { Batch,Contacts,brass,china,type V,type Finish } from './westMesh';

const toast=(p:V)=>.26+.81*Math.min(1,Math.max(0,(p[1]-1.214)/.039));
function turn(b:Batch,id:string,x:number,y:number,z:number,section:number[][],mat:Finish,n=20){
  b.mesh(id,new T.LatheGeometry(section.map(([r,h])=>new T.Vector2(r,h)),n).translate(x,y,z),mat);
}
function ticket(b:Batch,i:number,x:number,y:number,z:number){
  b.block('mount'+i,[x,y+.019,z],[.005,.038,.141],brass,.001);
  const label=new T.PlaneGeometry(.136,.035).rotateY(Math.PI/2).translate(x+.00255,y+.019,z);
  b.mesh('card'+i,label,{rect:[i%2*256,840+Math.floor(i/2)*72,256,-72],glow:.15});
}

function fruit(b:Batch,i:number,x:number,y:number,z:number){
  const shell=new T.LatheGeometry([[0,0],[.044,0],[.053,.016],[.051,.022],[.043,.02],[0,.018]]
    .map(([r,h])=>new T.Vector2(r,h)),40);
  const p=shell.getAttribute('position');
  for(let k=0;k<p.count;k++)if(Math.floor(k/6)%2)p.setXYZ(k,p.getX(k)*.926,p.getY(k),p.getZ(k)*.926);
  shell.computeVertexNormals();
  b.mesh('tart'+i,shell.translate(x,y,z),{color:0xbc6926,glow:.24,gloss:.48});
  turn(b,'custard'+i,x,y,z,[[.047,.018],[.042,.024],[0,.028]],china,16);
  for(let j=0;j<8;j++){
    const a=j*2.35+i,r=.013*Math.sqrt(j);
    const berry=new T.SphereGeometry(.0119,7,5).scale(1,1.21+.07*Math.sin(i+j),.97).rotateZ(Math.sin(a)*.5)
      .translate(x+r*Math.cos(a),y+.039-r*.14+.001*Math.sin(a),z+r*Math.sin(a));
    b.mesh('berry'+i+'/'+j,berry,j===2||j===5&&i%2?{color:0x421f38,gloss:.22}:{rect:[899,770,122,124],glow:.26});
  }
  const leaf=new T.SphereGeometry(1,6,3).scale(.019,.0023,.007).rotateZ(.49).rotateY(i-.57);
  b.mesh('mint'+i,leaf.translate(x-.012,y+.047,z),{color:0x779435,gloss:.51});
}

function opera(b:Batch,i:number,x:number,y:number,z:number){
  const a=-.23+i*.31;
  b.block('opera'+i,[x,y+.023,z],[.093,.046,.084],{rect:[261,915,246,106],glow:.28},.001,a);
  const glaze={color:0x371410,gloss:.24,glow:.14};
  b.block('icing'+i,[x,y+.048,z],[.094,.004,.085],glaze,.001,a);
  b.mesh('pearl'+i,new T.SphereGeometry(.011,8,5).translate(x,y+.0605,z+.008),{rect:[899,770,122,124],glow:.26});
  b.mesh('curl'+i,new T.TorusGeometry(.015,.002,4,10,Math.PI).rotateY(1.4+a)
    .translate(x-.009,y+.05,z-.007),glaze);
}

function chocolate(b:Batch,id:number,x:number,z:number,s:number,angle:number){
  const h=.031*s,w=.047*s,d=.126*s;
  const shell=new T.CylinderGeometry(1,1,d,20,7,true).rotateX(Math.PI/2);
  const p=shell.getAttribute('position'),uv=shell.getAttribute('uv');
  for(let i=0;i<p.count;i++){
    const u=p.getX(i),v=p.getY(i),a=p.getZ(i);
    const edge=1+.058*Math.sin(410*a+u*7+id)*(1-(2*a/d)**6);
    p.setXYZ(i,w*u*edge,h*Math.max(-.81,v*edge),a);
    uv.setXY(i,uv.getY(i),uv.getX(i));
  }
  shell.computeVertexNormals();
  const height=1.214+.81*h;
  b.mesh('roll'+id,shell.rotateY(angle).translate(x,height,z),
    {rect:[516,772,248,120],color:id%2?0xfffee7:0xe4caba,shade:toast,glow:.38});
  for(const k of [-1,1]){
    const end=new T.CircleGeometry(1,20);
    const p=end.getAttribute('position');
    for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)*w,h*Math.max(-.81,p.getY(i)),0);
    if(k<0)end.rotateY(Math.PI);
    b.mesh('end'+id+'/'+k,end.translate(0,0,k*d/2).rotateY(angle).translate(x,height,z),
      {rect:[770,769,124,125],shade:toast,glow:.29});
  }
}

export function desserts(b:Batch,ao:Contacts,croissant:T.BufferGeometry){
  const x=-5.012,z=-.62;
  for(const i of [-1,1]){
    const t=z+.292*i;
    b.block('tray'+i,[x,1.208,t],[.405,.01,.553],brass,.003);
    b.block('paper'+i,[x,1.2135,t],[.399,.001,.547],{rect:[3,915,250,106],glow:.17});
    for(const k of [-1,1])b.block('rim'+i+'/'+k,[x+k*.201,1.214,t],[.003,.012,.551],brass);
  }
  ticket(b,0,x+.224,1.203,z-.292);
  ticket(b,1,x+.224,1.203,z+.292);
  ticket(b,2,x+.224,1.3835,z+.292);
  ticket(b,3,x+.224,1.3835,z-.292);
  for(const [i,[dx,dz,s,a]] of [[.082,-.136,.84,.54],[-.095,-.182,.91,2.94],[.081,-.319,.93,-.76],
    [-.091,-.42,.89,3.53],[.084,-.478,.84,.24]].entries()){
    const g=croissant.clone().scale(s,s,s*(1+Math.sin(i)*.08)).rotateY(a).translate(x+dx,1.214,z+dz);
    b.mesh('croissant'+i,g,{rect:[512,0,512,512],shade:toast,color:[0xf7d3be,0xebb791,0xffe2c3,0xf4d5c4,0xfdbf95][i],glow:.34});
    ao.stamp(x+dx,1.214,z+dz,.104,.06,.82,1,a);
  }
  for(const [i,[dx,dz,s,a]] of [[.088,.137,1,.92],[-.077,.22,1.04,-.16],[.075,.313,.99,-.41],
    [-.091,.437,1.07,.26],[.092,.481,.94,.71]].entries()){
    chocolate(b,i,x+dx,z+dz,s,a);
    ao.stamp(x+dx,1.214,z+dz,.063,.081,.92,.75,a);
  }
  for(const side of [-1,1])for(const [i,[dx,dz]] of [[.075,.126],[-.075,.27],[.046,.441]].entries()){
    const u=x+dx,v=z+dz*side;
    turn(b,'plate'+side+'/'+i,u,1.3835,v,[[0,0],[.05,0],[.081,.009],[.082,.013],[.08,.015],[.067,.006],[0,.006]],china,18);
    ao.stamp(u,1.3835,v,.091,.091,.91);
    ao.stamp(u,1.3895,v,.067,.066,.8);
    if(side===-1)fruit(b,i,u,1.3895,v);
    else opera(b,i,u,1.3895,v);
  }
}
