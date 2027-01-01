// Reel's private local instance. One per worker, no CLI advertising or shared credentials.
import {createInterface} from 'node:readline';
import {isAbsolute,join} from 'node:path';
import {stat} from 'node:fs/promises';
import {once} from 'node:events';
import {randomBytes} from 'node:crypto';
import {format} from 'node:util';
const respond=msg=>process.stdout.write('REEL '+JSON.stringify(msg)+'\n');
console.log=console.info=(...args)=>process.stderr.write(format(...args)+'\n');
for(const k of ['OPENFILM_HOME','OPENFILM_LIBRARY']){
 if(!isAbsolute(process.env[k]||''))throw Error('Missing local storage');
}
// This workspace does not call cloud providers or refresh the community catalog.
const http=globalThis.fetch;
globalThis.fetch=(input,...args)=>{
 const url=new URL(typeof input==='string'||input instanceof URL?input:input.url);
 if(!['127.0.0.1','localhost','[::1]'].includes(url.hostname)||!['http:','https:'].includes(url.protocol))
   return Promise.reject(new Error('Reel 使用本地剪辑模式。'));
 return http(input,...args);
};
const {startStudio}=await import('./node_modules/openfilm/studio/server/server.mjs');
const {openProject}=await import('./node_modules/openfilm/studio/server/projects.mjs');
const s=await startStudio({port:0,advertise:false,stays:true,key:randomBytes(24).toString('hex'),
 openBrowser:()=>{},indexMedia:false});
const line=createInterface({input:process.stdin,crlfDelay:Infinity});
let exiting=false;
async function close(){
 if(exiting)return;exiting=true;
 const timer=setTimeout(()=>process.exit(0),4500);timer.unref();
 try{await s.close()}finally{process.exit(0)}
}
process.once('SIGTERM',close);process.once('SIGINT',close);
const parent=process.ppid;
setInterval(()=>{try{process.kill(parent,0)}catch{void close()}},4000).unref();
try {
 for await(const row of line){
  try{
   const m=JSON.parse(row);
   if(m.quit)break;
   let route='/',id='';
   if(m.folder){
    if(!isAbsolute(m.folder)||!(await stat(join(m.folder,'film.html'))).isFile())throw Error('No timeline');
    const p=await openProject(m.folder,{create:false});
    id=p.id;route='/projects/'+encodeURIComponent(id);
   }
   respond({url:s.origin+route+'?key='+s.key,id,children:[s.pagesOrigin,s.pluginOrigin],version:'0.6.4'});
  }catch{respond({error:'这份工程没能载入，请检查本期目录和 film.html。'})}
 }
} finally {await close()}
