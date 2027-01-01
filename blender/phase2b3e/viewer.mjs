/** Serve only the comparison page and the enumerated local evidence, on loopback. */
import { createServer } from 'node:http';
import { createReadStream, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = new URL('../../artifacts/',import.meta.url);
const files=new Map();
const add=(name)=>files.set('/'+name,fileURLToPath(new URL(name,root)));
add('phase2b3e/compare.html');
for(const key of ['D','A','F','Aisle','Walk','Other','Table','Stone','Low','Detail','Cloth','Mid']){
  const ref=['D','A','Walk'].includes(key)?'phase2b3d/reference':['F','Detail','Cloth'].includes(key)?'phase2b3d1/reference':'phase2b3e/approved';
  add(ref+'/Cycles-'+key+'.png');
  for(const prefix of ['baseline/A','baseline/B','release/C','static/D','reference/Cycles','structure/C','lighting/C','detail/C','review/C']){
    add('phase2b3e/'+prefix+'-'+key+'.png');
  }
}
for(let i=0;i<16;i++)add('phase2b3e/motion/C-'+i+'.png');
add('phase2b3e/wide/C-D.png');
add('phase2b3e/wide/C-D2.png');
const server=createServer((req,res)=>{
  if(req.url==='/'){res.writeHead(302,{Location:'/phase2b3e/compare.html'}).end();return}
  const file=files.get(req.url);
  if(!['GET','HEAD'].includes(req.method)||!file||!statSync(file,{throwIfNoEntry:false})?.isFile()){
    res.writeHead(404).end();return;
  }
  res.writeHead(200,{'Content-Type':file.endsWith('.png')?'image/png':'text/html; charset=utf-8',
    'X-Content-Type-Options':'nosniff','Cache-Control':'no-cache','Content-Length':statSync(file).size});
  if(req.method==='HEAD')res.end();else createReadStream(file).on('error',()=>res.destroy()).pipe(res);
});
server.listen(4188,'127.0.0.1',()=>console.log('http://127.0.0.1:4188/phase2b3e/compare.html'));
