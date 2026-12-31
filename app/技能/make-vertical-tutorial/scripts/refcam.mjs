// Run on Node 24 without any provider transport. Resolve selected local previews in CAM.
import {pathToFileURL} from 'node:url'
const root=process.env.FD_DATA || process.env.LOCALAPPDATA+'/FrameDesk/Complete'
const {createCAM}=await import(pathToFileURL(root+'/AVReview/library/vendor/cam/sdk/src/index.ts').href)
import fs from 'node:fs'
import path from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const bank = path.resolve(root+'/AVReview/library/cues')
const source = fs.realpathSync(process.argv[2])
assert.ok(source.startsWith(bank + path.sep))
const {key, images} = JSON.parse(fs.readFileSync(source,'utf8'))
assert.match(key,/^[0-9a-f]{64}$/)
assert.ok(images.length>0 && images.length<=16)
const cam=createCAM()
const review=cam.session({tenant:'local',project:'video-refs',session:key})
const mode='openai-responses'
const tools=[review.tool(mode)]
const results=[]
for(const item of images){
  const fp=fs.realpathSync(item.path)
  assert.ok(fp.startsWith(bank+path.sep+key+path.sep) && fp.endsWith('.jpg'))
  const jpg=fs.readFileSync(fp)
  const content=createHash('sha256').update(jpg).digest('hex')
  const data=jpg.toString('base64')
  const input=[{role:'user',content:[{type:'input_image',image_url:'data:image/jpeg;base64,'+data}]}]
  const first=review.prepare(mode,{tools,input})
  const id=first.images[0].id
  review.describe(id,item.label)
  const next=review.prepare(mode,{tools,input:[...input,{role:'assistant',content:'Indexed.'},{role:'user',content:'Recall by ID.'}]})
  assert.ok(next.stats.omitted>=1 && !JSON.stringify(next.body).includes(data))
  const [raw]=review.fetch([id])
  assert.equal(raw.data,data)
  results.push({label:item.label,id,sha256:content,omitted:next.stats.omitted,path:fp})
}
console.log(JSON.stringify(results))
cam.clear()
