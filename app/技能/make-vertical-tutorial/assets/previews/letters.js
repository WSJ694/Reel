/* 从第二课中观察再独立编写。画布按 960×540 设计。t 为 0 至 1。
   可传 opts={词组:["定位","选择","验证"],重音:[.06,.32,.58],标题:"确认变化",重点:"反馈",背景:"#09171c",透明:false}
   逐字模式传入 opts.字幕、opts.字点，后者为每字在本片段中的归一化时刻。
   示例计时只用于看动法，成片必须换成本期实测台词、数据与回执。 */
function drawLetterMotion(c,n,t,o={}) {
 const k=c.getContext("2d"),W=960,H=540, cx=480,cy=270,pi=Math.PI;
 const ink=o.字色||"#f3f6ee", mint=o.强调色||"#96f1cd",sun=o.暖色||"#ffb273",dim=o.浅色?"#43605f":"#84a5a4",bg=o.背景||"#09181d";
 const words=o.词组||["找到入口","作出选择","验证结果"],beats=o.重音||[.05,.305,.57],head=o.标题||"确认变化",focus=o.重点||"反馈";
 const cl=x=>Math.max(0,Math.min(1,x)),P=(s,d)=>cl((t-s)/d),S=(s,d)=>.5-.5*Math.cos(P(s,d)*pi),E=(s,d)=>1-(1-P(s,d))**4,back=(s,d)=>{let x=P(s,d)-1;return 1+2.1*x*x*x+1.1*x*x},L=(a,b,q)=>a+(b-a)*q;
 const face=(s,w=700)=>{k.font=w+' '+s+'px "Microsoft YaHei","PingFang SC",sans-serif';k.textAlign="center";k.textBaseline="middle"};
 const line=(x,y,X,Y,col=mint,w=4)=>{k.strokeStyle=col;k.lineWidth=w;k.lineCap="round";k.beginPath();k.moveTo(x,y);k.lineTo(X,Y);k.stroke()};
 const rect=(x,y,w,h,r,co)=>{if(w<.01||h<.01)return;k.fillStyle=co;k.beginPath();k.roundRect(x,y,w,h,Math.min(Math.max(r,0),h/2,w/2));k.fill()};
 const circle=(x,y,r,co)=>{if(r<=.01)return;k.fillStyle=co;k.beginPath();k.arc(x,y,r,0,pi*2);k.fill()};
 const put=(str,x,y,size,co=ink,weight=700,max=890,outline=0)=>{face(size,weight);k.fillStyle=co;k.strokeStyle=co;k.lineWidth=outline||1;if(outline)k.strokeText(str,x,y,max);else k.fillText(str,x,y,max)};
 const group=(x,y,rot,sz,opacity,fn)=>{k.save();k.translate(x,y);k.rotate(rot);k.scale(sz,sz);k.globalAlpha*=cl(opacity);fn();k.restore()};
 const clip=(x,y,w,h,fn)=>{k.save();k.beginPath();k.rect(x,y,w,h);k.clip();fn();k.restore()};
 const tick=(x,y,u)=>{if(u<=0)return;line(x-13,y,x-13+10*cl(u*2),y+10*cl(u*2),mint,5);if(u>.5)line(x-3,y+10,x-3+19*(u*2-1),y+10-22*(u*2-1),mint,5)};
 const deck=(x,y,j)=>{rect(x-117,y-77,234,154,13,j===1?mint:ink);put('0'+(j+1),x-78,y-34,27,bg);put(words[j],x,y+20,32,bg,700,210)};
 const slot=j=>[194,480,766][j];
 const part=(s,d,x)=>S(s,d)*x;
 const lanes=(j)=>[142,268,394][j];
 const num=String(n).padStart(2,"0");
 const idx=t>=beats[2]?2:t>=beats[1]?1:0;
 const sentence=o.字幕||"确定结果后再保存";
 k.save();k.setTransform(c.width/W,0,0,c.height/H,0,0);k.clearRect(0,0,W,H);
 if(!o.透明){rect(0,0,W,H,0,bg);const g=k.createRadialGradient(500,220,0,500,220,610);g.addColorStop(0,o.浅色?"#fffdf670":"#17414279");g.addColorStop(1,"#07141a00");rect(0,0,W,H,0,g)}
 switch(n){
 case 1:{
  let a=P(.04,.26),b=Math.max(0,t-.3),dy=a<1?-425*(1-a*a):26*Math.sin(b*83)*Math.exp(-20*b);
  group(cx,cy+dy,0,1,1,()=>{put("01", -258,0,130,sun,850);put(head,98,1,93,ink,850,508);line(-328,89,-328+656*E(.29,.2),89,sun,5)});break}
 case 2:{
  const u=back(.03,.26);group(225,270,0,u,u,()=>put("02",0,0,168,mint,880));
  clip(345,160,600,220,()=>put(head,600-486*(1-E(.23,.42)),270,102,ink,800,483));break}
 case 3:{
  ["第一步","选择文件"].forEach((v,j)=>{let y=209+j*124;clip(80,y-55,800,110,()=>{put(v,cx,y-130*S(.16+j*.085,.25),82,j?ink:dim);put(["第二步",head][j],cx,y+130*(1-E(.39+j*.085,.29)),82,j?ink:mint)})});break}
 case 4:{
  let a=S(.15,.39);group(L(cx,143,a),L(270,76,a),0,L(1,.36,a),1,()=>put(head,0,0,97,mint));
  group(cx,290+90*(1-E(.46,.32)),0,1,S(.45,.16),()=>{line(-310,76,310,76,dim);for(let i=0;i<14;i++){let h=(18+129*Math.sin(i*.31+.1)**2)*E(.43+.013*i,.19);rect(i*45-307,70-h,32,h,6,i===7?sun:"#447276")}});break}
 case 5:{
  const a=S(.29,.5),b=E(.015,.23),edge=S(.55,.21);
  const tmp=document.createElement("canvas");tmp.width=W;tmp.height=H;const m=tmp.getContext("2d");
  m.save();m.translate(cx+60*a,270);m.scale(1+6*a,1+6*a);m.font='900 241px "Microsoft YaHei",sans-serif';m.textAlign="center";m.textBaseline="middle";m.fillText("穿越",0,0);m.restore();
  m.globalAlpha=edge;m.fillRect(0,0,W,H);m.globalAlpha=1;m.globalCompositeOperation='source-in';
  let grad=m.createLinearGradient(15,33,850,420);grad.addColorStop(0,"#20a2a0");grad.addColorStop(.62,"#96f1cd");grad.addColorStop(1,"#ffc383");
  m.fillStyle=grad;m.fillRect(0,0,W,H);m.globalCompositeOperation='source-atop';
  for(let j=0;j<20;j++){m.beginPath();m.arc(630+80*a,465,40+j*40-35*t,0,2*pi);m.strokeStyle="rgba(7,38,42,"+(.65-.54*edge)+")";m.lineWidth=7;m.stroke()}
  k.globalAlpha=b;k.drawImage(tmp,0,0);group(cx,270,0,1,S(.69,.13),()=>put(head,0,0,91,'#092d30',800));break}
 case 6:{
  group(cx,196,0,1,E(.03,.19),()=>put("从动作到",0,0,93,dim,820,805,3.8));
  group(cx,332,0,1.22-.22*E(.23,.34),E(.23,.18),()=>put(focus,0,0,143,mint,860,648));break}
 case 7:{
  rect(0,199,960,142,0,mint);for(let j=-1;j<8;j++){let x=150+j*314-t*942;put(words[(j+3)%3],x,270,48,bg,800,233);circle(x+151,270,10,bg)}break}
 case 8:{
  words.forEach((v,j)=>{let a=back(beats[j],.16);group(slot(j),270-126*(1-a),0,.61+a*.39,a*2,()=>put(v,0,0,50,j===idx?mint:ink,800,255))});break}
 case 9:{
  let a=back(.27,.33);put("关键是",344-107*a,270,62,ink);put(focus,609+35*a,270,62+100*a,a>.22?sun:ink,840,440);break}
 case 10:{
  put(head,cx,270,109,ink,850);k.save();k.beginPath();k.arc(0,H,1140*S(.22,.44),0,pi*2);k.clip();rect(0,0,W,H,0,sun);put(head,cx,270,109,bg,850);k.restore();break}
 case 11:{
  for(let j=0;j<24;j++){let x=(j%8-3.5)*82,y=(Math.floor(j/8)-1)*86,u=S(.19+Math.abs(x)/2600,.31);group(cx+x*(1-u),cy+y*(1-u),u*pi/2,1-u,1-u,()=>rect(-29,-29,58,58,8,j%4?mint:sun))}
  let v=back(.55,.28);group(cx,cy-40*(1-v),0,v,v,()=>put("24",0,0,216,mint,855));break}
 case 12:{
  let a=E(.03,.38);line(174,220,786,220,dim,4);circle(174+612*a,220,17,mint);
  group(480,344+(1-E(.4,.24))*39,0,1,S(.4,.18),()=>put("结论  ·  "+head,0,0,55,ink,780));break}
 case 13:{
  group(cx,cy-7*Math.sin(t*2*pi),0,.992+.027*(1-Math.cos(2*pi*t))/2,1,()=>put("为什么要这样做？",0,0,78,mint,790,843));break}
 case 14:case 15:{
  words.forEach((v,j)=>{let a=E(beats[j],.2)*(j<2?1-S(beats[j+1],.15):1),y=lanes(j)+(n===15?72-150*S(.08,.74):0);
   put(v,cx,y,64,dim,750,804);if(n===14){group(cx,y,0,1,a,()=>put(v,0,0,64,j===1?sun:ink,750))}else{let x=E(beats[j],.24);clip(140,y-47,x*700,95,()=>put(v,cx,y,64,j===1?mint:ink,750))}});break}
 case 16:case 30:{
  const txt=Array.from(n===16?o.短词||"空间转场":sentence),step=Math.min(n===16?142:93,800/txt.length);
  txt.forEach((v,j)=>{let at=o.字点?.[j]??(.07+j*(n===16?.155:.09)),a=P(at,.125),w1=n===16?Math.sin(a*pi)*15:0;
   put(v,cx+(j-(txt.length-1)/2)*step,270-w1,step*.84,a>.1?(n===30?mint:sun):dim,770)});break}
 case 17:case 18:{
  const xx=delay=>194+286*S(beats[1]+delay,.159)+286*S(beats[2]+delay,.159);
  face(47,760);
  const widths=words.map(v=>Math.min(222,k.measureText(v).width)/2);
  const half=delay=>widths[0]+(widths[1]-widths[0])*S(beats[1]+delay,.159)+(widths[2]-widths[1])*S(beats[2]+delay,.159);
  const x=xx(0),hw=half(0)+18;
  words.forEach((v,j)=>put(v,slot(j),270,47,ink,760,222));
  if(n===17){k.save();k.beginPath();k.roundRect(x-hw,218,hw*2,104,21);k.clip();k.fillStyle=mint;k.fillRect(x-hw-2,216,hw*2+4,108);words.forEach((v,j)=>put(v,slot(j),270,47,bg,760,222));k.restore()}
  if(n===18)line(xx(.084)-half(.084),321,x+half(0),321,sun,8);break}
 case 19:{
  let a=E(.16,.21),b=S(.39,.27);put("文件",264,270,74,dim);
  group(574,270-107*b,0,1,1-.64*b,()=>{put("未保存",0,0,84,ink);if(a>0)line(-157,16,-157+310*a,15-32*a,"#fa816c",9)});
  group(574,382-101*b,0,1,b,()=>put("已保存",0,0,89,mint,800));break}
 case 20:{
  const a=S(.32,.29);["先","再","最后"].forEach((v,j)=>{const x=slot(j);put(v,x,240-86*a,49,t>j*.088?sun:ink);
   group(x,257,0,1,a,()=>{if(j<2)line(10,0,10+267*E(.53+j*.09,.17),0,dim);circle(0,0,11,mint);
    group(0,97,0,1,E(.54+j*.06,.24),()=>put(words[j],0,0,41,ink,700,219))})});break}
 case 21:case 25:{
  words.forEach((v,j)=>{let a=n===21?E(beats[j],.19):1,y=lanes(j),col=j===idx?ink:dim;
  group(cx,y,0,1,a,()=>{circle(-196,1,22,o.浅色?"#c2ddd1":"#25474a");put(v,19+40*(1-a),0,49,n===21?ink:col,760,325);tick(-196,0,S(n===21?.79:beats[j]+.207,.101))})});break}
 case 22:{
  for(let j=0;j<3;j++){let a=back(.04+.176*j,.38);group(L(-140,slot(j),a),352-a*82,(1-a)*-.49+(j-1)*.067,.83+.17*a,a,()=>deck(0,0,j))}break}
 case 23:{
  let y=79;words.forEach((v,j)=>{let a=S(beats[j],.14)*(j<2?1-S(beats[j+1],.14):1);rect(187,y,586,80+76*a,14,o.浅色?"#d4e5d9":"#1c373d");
  put(v,469,y+40,36,a>.5?mint:ink,730,456);line(703,y+40,728,y+40,mint);line(716,y+28+a*12,716,y+52-a*12,mint);
  clip(205,y+76,545,73*a,()=>put(["先看原位置","解释选择原因","确认状态变化"][j],473,y+109,28,ink,480));y+=97+76*a});break}
 case 24:{
  words.forEach((v,j)=>{let a=E(beats[j],.26),w=24+210*a;rect(slot(j)-w/2,270-42*a-12,w,24+84*a,56,j===idx?sun:mint);
  clip(slot(j)-w/2,225,w,95,()=>group(slot(j),270,0,1,S(beats[j]+.065,.18),()=>put(v,0,0,39,bg,760,209)))});break}
 case 26:{
  let x=383+26*Math.cos(t*pi),y=290+10*Math.sin(t*2*pi);
  for(let i=0;i<8;i++){let yy=y+(i-3.5)*29;k.beginPath();k.ellipse(x,yy,105,34,.02,0,pi*2);k.strokeStyle=i===3?mint:"#689499";k.lineWidth=10;k.stroke()}
  circle(x+98,y-22,12,sun);let a=S(.1,.23),b=E(.31,.19);line(x+98,y-22,L(x+98,612,a),L(y-22,152,a),sun,4);if(a===1)line(612,152,612+213*b,152,sun,4);
  group(716,107,0,1,S(.47,.21),()=>put("复位弹簧",0,0,45,ink));break}
 case 27:{
  const chars=Array.from(sentence),size=Math.min(63,800/chars.length),a=Math.min(chars.length,Math.floor(P(.055,.7)*(chars.length+1))),x=cx-size*chars.length/2;
  chars.slice(0,a).forEach((v,j)=>put(v,x+(j+.5)*size,271,size-3,ink,680));if(t<.74||Math.sin(t*40)>0)rect(x+a*size+6,231,5,78,2,mint);break}
 case 28:{
  const arr=["检查文件类型","仅在确认结果后保存","保留原始记录"];arr.forEach((v,j)=>put(v,cx,lanes(j),57,ink));
  let a=S(.095,.36);k.save();k.globalAlpha=.68*a;rect(0,0,W,lanes(1)-53,0,bg);rect(0,lanes(1)+53,W,220,0,bg);k.restore();
  line(210,319,210+540*a,319,mint,5);break}
 case 29:{
  ["入口","选择","验证"].forEach((v,j)=>{const x=slot(j);put(v,x,162,59,j===idx?mint:dim);put(["Entry","Choice","Check"][j],x,376,44,j===idx?mint:dim,560);let a=S(beats[j],.18);if(a>0)line(x,215,x,215+112*a,j===idx?mint:dim,3)});break}
 case 31:{
  const a=S(.1,.21),b=S(.54,.29);
  group(480,270,.075*b,1-.36*b,1,()=>{
   rect(-318,-174,636,348+28*b,7,ink);rect(-303,-159,606,318,1,"#26746e");circle(179,-49,67,sun);
   clip(-303,-159,606,318,()=>{for(let j=0;j<6;j++)circle(-292+j*140,151+45*Math.sin(j),113+j*10,j%2?"#102d36":"#174c53")});
   for(const x of [-1,1])for(const y of [-1,1]){let u=x*(403-75*a),v=y*(225-35*a);group(0,0,0,1,1-b,()=>{line(u,v,u-x*57,v,mint,6);line(u,v,u,v-y*46,mint,6)})}
  });k.save();k.globalAlpha=Math.exp(-((t-.415)**2)/.0019)*.72;rect(0,0,W,H,0,ink);k.restore();break}
 }
 k.restore()
}
if(typeof window!=="undefined")window.drawLetterMotion=drawLetterMotion;
