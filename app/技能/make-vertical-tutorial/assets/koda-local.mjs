/* 独立实现。输入为本地 Koda 目录中的 ID、参数对象及相对帧号。输出为 React/CSS 样式。 */
const supported=['brightness','saturate','blur','zoom','dissolve','push','wipe'];
export function effectAt(catalog,id,params,frame,duration){
  const row=catalog.find(x=>x.id===id);
  if(!row || !supported.includes(row.name) || row.needs!=='css' || id!=='builtin.'+row.name+'@1')
    throw Error('本地适配器不支持此效果');
  if(!Number.isInteger(frame)||!Number.isInteger(duration)||duration<2||frame<0||frame>=duration)
    throw RangeError('帧号需落在本段帧范围内');
  const norm={}, before={},after={};
  if(Object.keys(params).some(k=>!Object.hasOwn(row.params,k)))throw Error('未知参数');
  for(const [k,field] of Object.entries(row.params)){
    const v=Object.hasOwn(params,k)?params[k]:field.default;
    if(field.type==='number'&&(!Number.isFinite(v)||v<field.min||v>field.max))throw RangeError(k);
    if(field.type==='enum'&&!field.values.includes(v))throw Error(k);
    norm[k]=v;
  }
  const p=frame/(duration-1), t=norm.easing==='ease-in-out'?p*p*(3-2*p):p;
  const axis=norm.direction==='left'||norm.direction==='right'?'X':'Y';
  const sign=norm.direction==='left'||norm.direction==='up'?-1:1;
  const move=a=>'translate'+axis+'('+(sign*a*100)+'%)';
  switch(row.name){
   case 'brightness': case 'saturate':before.filter=row.name+'('+norm.amount+')';break;
   case 'blur':before.filter='blur('+norm.radius+'px)';break;
   case 'zoom':before.transformOrigin=norm.x+'% '+norm.y+'%';before.transform='scale('+(norm.from+(norm.to-norm.from)*t)+')';break;
   case 'dissolve': after.opacity=t; break;
   case 'push':before.transform=move(t);after.transform=move(t-1);break;
   case 'wipe': {
    const box=[0,0,0,0];
    box[({up:0,right:1,down:2,left:3})[norm.direction]]=(1-t)*100;
    after.clipPath='inset('+box.map(x=>x+'%').join(' ')+')';break;
   }
  }
  return {id,implementation:'本地 CSS 独立实现',frame,duration,params:norm,before,after};
}
