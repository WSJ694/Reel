// Optimistic write using OpenFilm's own cross-process compare-and-replace.
import {readFile,stat,lstat} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';
import {readFilmUtf8} from './node_modules/openfilm/plugins/film/lib/film-doc.mjs';
import {keepFilm,compare} from './node_modules/openfilm/plugins/film/server/person-merge.mjs';
import {replaceIfStill} from './node_modules/openfilm/plugins/film/server/person-edits.mjs';
const digest=b=>createHash('sha256').update(b).digest('hex');
const fail=msg=>{throw new Error(msg)};
try{
 const [dir,base,incoming,width,height,edits='[]']=process.argv.slice(2);
 const file=join(dir,'film.html'),state=join(dir,'.openfilm','settings.json');
 if(!(await lstat(file)).isFile()||resolve(file)===resolve(incoming))fail('请使用独立的待写入文件。');
 if((await stat(incoming)).size>16*1024**2)fail('时间线体积异常。');
 const before=await readFile(file),after=await readFile(incoming);
 if(digest(before)!==base)fail('时间线已有新改动，请重新读取并合并。');
 const a=readFilmUtf8(before),b=readFilmUtf8(after);
 for(const doc of [a,b])if(!doc.utf8||!doc.value||doc.problems.length)fail('时间线语法需要修正。'+doc.problems.join(' ').slice(0,240));
 if(JSON.parse(await readFile(state,'utf8')).fps!==120)fail('帧率已变动，请先核对本期设置。');
 if(a.value.stage.w!==+width||a.value.stage.h!==+height)fail('手动画幅已改变，请核对后再写入。');
 if(b.value.stage.w!==+width||b.value.stage.h!==+height)fail('候选画幅与本期不一致。');
 const locks=a.value.tracks.map((t,i)=>t.locked?i:-1).filter(i=>i>=0);
 for(const i of locks)if(!isDeepStrictEqual(a.value.tracks[i],b.value.tracks[i]))fail('请保留用户锁定的轨道与位置。');
 if(locks.length&&(!isDeepStrictEqual(a.value.keyframes,b.value.keyframes)||!isDeepStrictEqual(a.value.stage,b.value.stage)||
    a.text.split(/<body\b/i)[0]!==b.text.split(/<body\b/i)[0]))fail('已锁轨道使用的全局样式须保留。');
 if(digest(after)+'.html'!==incoming.split(/[\\/]/).pop())fail('候选文件在提交时有变化。');
 const mark=JSON.parse(await readFile(join(dir,'.reel.json'),'utf8'));
 if(mark.paused)fail('写入已暂停。');
 const split=k=>k.split('\0');
 const ids=doc=>doc.tracks.flatMap(t=>t.clips.map(c=>c.id));
 const topology=doc=>new Map(doc.tracks.flatMap((t,i)=>t.clips.map(c=>[c.id,i])));
 function diff(old,next){
   const {apart,moved}=compare(keepFilm(old),keepFilm(next));
   const keys=new Set([...apart,...moved.map(id=>'track\0'+id)]);
   const l=topology(old),r=topology(next);
   for(const [id,i] of l)if(r.has(id)&&r.get(id)!==i)keys.add('track\0'+id);
   // Preserve relative order even when the track membership stays the same.
   const common=ids(old).filter(id=>r.has(id)), now=ids(next).filter(id=>l.has(id));
   common.forEach((id,i)=>{if(now[i]!==id)keys.add('order\0'+id)});
   return keys;
 }
 const guard=new Set(mark.guard||[]);
 if(mark.saved){
   if(!/^[0-9a-f]{64}$/.test(mark.saved))fail('基准版本异常。');
   const snap=await readFile(join(dir,'..','..','剪辑台备份',mark.saved+'.html'));
   if(digest(snap)!==mark.saved)fail('基准快照已变化。');
   if(base!==mark.saved)for(const k of diff(readFilmUtf8(snap).value,a.value))guard.add(k);
 }else for(const id of ids(a.value))guard.add('clip\0'+id);
 const requested=new Set(JSON.parse(edits));
 const changed=diff(a.value,b.value);
 const protectedIds=new Set([...guard].map(k=>split(k)[1]).filter(Boolean));
 for(const k of changed){
   const [kind,id]=split(k);
   if(id&&requested.has(id)&&protectedIds.has(id))continue;
   if(guard.has(k)||guard.has('clip\0'+id)||(kind==='clip'&&protectedIds.has(id)))
     fail('候选会覆盖手动调整，请从最新版本继续剪辑。涉及 '+(id||kind));
 }
 for(const k of guard)if(requested.has(split(k)[1])&&changed.has(k))guard.delete(k);
 const sources=doc=>new Set(doc.tracks.flatMap(t=>t.clips.map(c=>c.src)));
 const past=sources(a.value);
 for(const src of sources(b.value)){
   if(past.has(src)||!src)continue;
   const rel=String(src).split(/[?#]/)[0];
   if(!rel||rel.startsWith('/')||rel.includes('\\')||/^[a-z]+:/i.test(rel)||rel.split('/').includes('..'))fail('请使用工程内的相对路径。');
   const matches=await stat(join(dir,rel)).catch(()=>null);
   if(!matches?.isFile()||matches.size===0)fail('新增片段缺少本地素材 '+rel);
 }
 if(!await replaceIfStill(file,before,after))fail('写入期间时间线已更新，请重新读取。');
 console.log(JSON.stringify({saved:digest(after),guard:[...guard]}));
}catch(e){console.error(e.message);process.exitCode=2}
