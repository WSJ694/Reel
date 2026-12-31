'use strict'
const fs = require('node:fs'), path=require('node:path'), os=require('node:os')
const home=os.homedir(), runtime=path.join(home,'.cache','codex-runtimes','codex-primary-runtime','dependencies')
function canvasLib(){
  const name='@napi-rs/canvas', options=[__dirname,path.join(home,'.fangmu-motion'),path.join(runtime,'node')]
  if(process.env.FM_RUNTIME) options.unshift(path.resolve(process.env.FM_RUNTIME))
  try{return require(require.resolve(name,{paths:options}))}
  catch(err){throw new Error('没有找到可用的 @napi-rs/canvas。请核对 Node 版本、平台和依赖目录。见 references/run.md。\n'+err.message)}
}
const tool=name=>{
  if(process.env[name.toUpperCase()]) return process.env[name.toUpperCase()]
  const binary=process.platform==='win32'?name+'.exe':name
  for(const d of [...(process.env.PATH||'').split(path.delimiter),path.join(home,'.local','share','ui-motion-explainer-runtime','bin'),path.join(home,'.fangmu-motion','bin'),'/opt/homebrew/bin','/usr/local/bin']){
    if(d&&path.isAbsolute(d)&&fs.existsSync(path.join(d,binary)))return path.join(d,binary)
  }
  return binary
}
module.exports={canvasLib,tool}
