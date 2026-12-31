'use strict';
/*
 * node scripts/examples.cjs <新输出目录> [数据.json] [--frames]
 * 默认数据见 assets/demo/data.json。period 写入日期，regions 分四区，previous 和 current
 * 依次填上周、本周周一至周日的非负整数元。首区是选中态，文件名固定为 east.png。
 * 加 --frames 另存 frame-00.png 至 frame-20.png，逐帧从全国切至首区。
 */
const fs=require('node:fs'),path=require('node:path');
const {createCanvas,Path2D,GlobalFonts}=require('./runtime.cjs').canvasLib();
const args=process.argv.slice(2),animate=args.includes('--frames');
const params=args.filter(arg=>arg!=='--frames');
if(!params[0]||params.length>2||args.includes('--help')){
 console.log('node scripts/examples.cjs <新输出目录> [数据.json] [--frames]');
 process.exit(args.includes('--help')?0:1)
}
const dest=path.resolve(params[0]),dataFile=params[1]||path.join(__dirname,'../assets/demo/data.json');
const data=JSON.parse(fs.readFileSync(dataFile,'utf8').replace(/^\uFEFF/,''));
const {period,regions}=data;
const label=(v,n)=>typeof v==='string' && v.trim() && [...v].length<=n && !/[\u0000-\u001F\u007F]/.test(v);
const week=v=>Array.isArray(v)&&v.length===7&&v.every(x=>Number.isSafeInteger(x)&&x>=0&&x<=99999999);
if(!label(period,20)||!Array.isArray(regions)||regions.length!==4||
 !regions.every(r=>r&&label(r.name,4)&&r.name!=='全国'&&week(r.previous)&&week(r.current))||
 new Set(regions.map(r=>r.name)).size!==4)
 throw Error('数据格式错误。请参考 assets/demo/data.json，日期最多 20 字，4 个不同的地区名各 1 至 4 字，两周各含 7 个 0 至 99999999 的整数金额。');
if(!GlobalFonts.registerFromPath(path.join(__dirname,'../assets/fonts/JiangChengYuanTi-600W.ttf'),'FM'))
 throw Error('缺少包内字体 JiangChengYuanTi-600W.ttf');
const source=regions.map(r=>[r.previous,r.current]);
const sum=v=>v.reduce((a,b)=>a+b,0),series=[0,1].map(w=>source.reduce((p,s)=>p.map((a,i)=>a+s[w][i]),Array(7).fill(0)));
const num=x=>Math.round(x).toLocaleString('en-US'),pct=(n,d=1)=>n.toLocaleString('en-US',{maximumFractionDigits:d})+'%';
const ratio=(n,b)=>b?100*(n-b)/b:null;
const diff=(n,b)=>ratio(n,b)===null?'—':pct(ratio(n,b),2);
const sign=x=>x<0?'-':x>0?'+':'';
const total=sum(series[1]),before=sum(series[0]),change=total-before;
const files=['chart.png','east.png','slides.png','report.png'];
const frames=animate?Array.from({length:21},(_,i)=>i):[0,20];
const frameName=f=>'frame-'+String(f).padStart(2,'0')+'.png';
if(animate)files.push(...frames.map(frameName));
fs.mkdirSync(dest,{recursive:true});
for(const f of files)if(fs.existsSync(path.join(dest,f)))throw Error('目标文件已存在，请另选目录 '+f);
function saveImage(filename,can){fs.writeFileSync(path.join(dest,filename),can.toBuffer('image/png'),{flag:'wx'})}
const white='#ffffff',ink='#121316',tau=2*Math.PI;
const clamp=x=>Math.max(0,Math.min(1,x)),mix=(a,b,t)=>a+(b-a)*t;
const c=createCanvas(2200,1000);
let g=c.getContext('2d');
g.lineJoin='round';g.lineCap='round';
function group(f){g.save();f();g.restore()}
function alpha(a,f){if(a<.001)return;group(()=>{g.globalAlpha*=clamp(a);f()})}
function loc(x,y,r,z,f){group(()=>{g.translate(x,y);g.rotate(r);g.scale(z,z);f()})}
function box(x,y,w,h,r,c,sw=0,bc){g.beginPath();g.roundRect(x,y,w,h,r);if(c){g.fillStyle=c;g.fill()}if(sw){g.strokeStyle=bc;g.lineWidth=sw;g.stroke()}}
function clip(x,y,w,h,r,f){group(()=>{box(x,y,w,h,r);g.clip();f()})}
function circ(x,y,r,c,sw=0,bc){g.beginPath();g.arc(x,y,Math.max(.01,r),0,tau);if(c){g.fillStyle=c;g.fill()}if(sw){g.strokeStyle=bc;g.lineWidth=sw;g.stroke()}}
function pth(d,c,w=0,bc){let p=new Path2D(d);if(c){g.fillStyle=c;g.fill(p)}if(w){g.lineWidth=w;g.strokeStyle=bc;g.stroke(p)}}
function seg(x,y,xx,yy,w,c){g.beginPath();g.moveTo(x,y);g.lineTo(xx,yy);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
function grad(x,y,xx,yy,...colors){let a=g.createLinearGradient(x,y,xx,yy);colors.forEach((c,i)=>a.addColorStop(i/(colors.length-1),c));return a}
function light(x,y,w,h,col,a=1){alpha(a,()=>{g.translate(x,y);g.scale(w,h);let c=g.createRadialGradient(0,0,0,0,0,1);c.addColorStop(0,col);c.addColorStop(1,col.slice(0,7)+'00');g.fillStyle=c;g.fillRect(-1,-1,2,2)})}
function shadow(c,r,f,y=0){group(()=>{g.shadowColor=c;g.shadowBlur=r;g.shadowOffsetY=y;f()})}
function ring(x,y,r,start,len,w,col){g.beginPath();g.arc(x,y,Math.max(.01,r),start,start+len);g.strokeStyle=col;g.lineWidth=w;g.stroke()}

function tw(txt,z){g.font=z+'px "FM"';return g.measureText(txt).width}
function tx(v,x,y,z,c=white,k='PFS',align='center',max=1700,st=0,sc=ink){
 g.font=z+'px "FM"';g.textAlign=align;g.textBaseline='alphabetic';
 const m=g.measureText(v),ty=y+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2;
 if(st){g.strokeStyle=sc;g.lineWidth=st;g.strokeText(v,x,ty,max)}
 const w={LT:.016,AVB:.018,AVH:.038,PFS:.003,PFM:0}[k];
 if(w){g.strokeStyle=c;g.lineWidth=z*w;g.strokeText(v,x,ty,max)}
 g.fillStyle=c;g.fillText(v,x,ty,max)
}
function icon(key,x,y,z,col,width=2){
 const paths={
 CalendarRange:'M3 6H21V20H3ZM3 10H21M8 4V8M16 4V8M7 15H17',
 CalendarDays:'M3 6H21V20H3ZM3 10H21M8 4V8M16 4V8M8 15H9M15 15H16',
 ChartNoAxesCombined:'M3 14L9 8L14 11L21 3M6 19V21M12 16V21M18 12V21',
 TrendingUp:'M3 18L9 12L13 15L21 6M14 6H21V13',
 TrendingDown:'M3 6L9 12L13 9L21 18M14 18H21V11',
 ArrowUpRight:'M5 19L19 5M6 5H19V18',
 ArrowDownRight:'M5 5L19 19M6 19H19V6'
 };
 loc(x-z/2,y-z/2,0,z/24,()=>pth(paths[key],null,width,col));
}

const dark='#14131e',mute='#64636f',violet='#6960e6',coral='#f1694d';
function speed(n){n=clamp(n);return n*n*(3-2*n)}
function ribbons(i,w,h,t){
 const [base,mid,deep,edge,stroke]=[
 ['#eef1ff','#abb9ff','#6159ed','#c0d9ff','#695ee7'],
 ['#fff3e5','#ffcca1','#ff8250','#fff1c6','#ee762e'],
 ['#ffebec','#ffada8','#f64465','#ffd8dd','#e34c61']][i];
 box(0,0,w,h,0,grad(0,h,w,0,white,base,base,mid));
 light(w-75,85,230,240,deep,.48)
 group(()=>{
  g.translate(w,0);g.scale(1,1);
  let dx=t*23;
  for(let b=0;b<3;b++){
   group(()=>{
    g.translate(dx*(b===1?-1:1)+(b*54)-48,b*34);
    const skirt=b===0?'M -496 322 C -154 221 -185 -104 80 -41 L 100 365 Z':b===1?'M -479 336 C -160 225 -162 -14 84 30 L 115 342 Z':'M -440 333 C -203 174 -156 48 75 65 L 102 330 Z';
    let sh=grad(-259,53,-24,270,edge,white,mid,deep,mid,edge,white);
    alpha([.9,.76,.85][b],()=>shadow(deep+'66',40,()=>pth(skirt,sh,2,'#ffffffad'),-8));
    for(let k=0;k<=28;k++){
     let f=k/28; let x=-472+180*f,y=-40+b*53+80*f;
     let shape='M '+x+' 322 C '+(-168+40*f)+' '+(213+61*f)+' '+(-191+62*f)+' '+(y-40+b*23)+' 86 '+y;
     alpha((1-f)*.55,()=>pth(shape,null,k%3?1:2,k%4?'#ffffff92':stroke+'96'));
    }
   })
  }
 });
 box(0,0,w,h,0,grad(0,0,w*.94,h*.16,base,base+'f6',base+'f9',base+'ff',base+'de',base+'aa',base+'17',base+'00'));
}
function metric(i,x,w,name,n,p,t){
 const y=170,h=287;
 loc(x,y,0,1,()=>{
  clip(0,0,w,h,40,()=>ribbons(i,w,h,t));
  box(1,1,w-2,h-2,39,null,2,['#6664cb21','#f28e421f','#f35e7528'][i]);
  const col=['#5656be','#a85e25','#b73754'][i];
  box(38,32,64,64,21,'#ffffffcc',1,'#ffffff');
  icon(['ChartNoAxesCombined','CalendarRange',n<0?'TrendingDown':'TrendingUp'][i],70,64,39,col,2.4)
  tx(name,120,64,i?41:44,dark,'PFS','left',i?w-154:365)
  if(i===0){
   let txt=p===null?'—':pct(p,2),wd=Math.min(254,tw(txt,35,'AVB')+82);
   box(505,34,wd,58,29,'#ffffffb8',1.5,'#ffffffd6')
   if(p)icon(p<0?'ArrowDownRight':'ArrowUpRight',539,63,36,col,2.8);else seg(529,63,547,63,4,col);
   tx(txt,564,65,35,col,'AVB','left',175)
  }
  let z=i?94:134,unit=i?60:83,prefix=(i===2?sign(Math.round(n)):'')+'¥';
  tx(prefix,39,i?194:194,unit,dark,'AVH','left');
  let left=39+tw(prefix,unit,'AVH')+13;tx(num(Math.abs(n)),left,i?188:185,z,dark,'AVH','left',w-left-41);;
 })
}
function header(frame,t){
 loc(51,34,0,2.18,()=>{
  let l=grad(0,37,39,9,'#5e5bdd','#6460df','#8da2ff')
  pth('M4 26C9 28 18 29 23 21S32 3 45 7C31 9 36 35 16 35C10 35 6 31 4 26Z',l);
  pth('M2 21C9 20 11 8 23 10C17 13 16 24 9 24C6 24 4 23 2 21Z','#9a9bff')
  pth('M9 36C21 43 29 32 34 23Q39 15 46 17C37 21 37 42 21 42Q14 42 9 36Z',l)
 });
 tx('销售看板',177,85,61,dark,'LT','left');
 box(578,32,1054,106,37,'#eeeff4',1.5,'#e5e6eb')
 let z=1-Math.exp(-6*clamp(frame/8))*(1+6*clamp(frame/8)); z=frame>=8?1:z;
 const h=1-.06*Math.sin(clamp(frame/7)*Math.PI);
 loc(694+206*z,85,0,h,()=>shadow('#0f122332',10,()=>box(-99,-45,198,90,29,grad(0,-45,0,45,'#32323d','#12121e')),6));
 ['全国',...regions.map(r=>r.name)].forEach((v,i)=>{
  let x=694+206*i;tx(v,x,85,43,mute,'PFS','center',174)
  clip(694+206*z-99,40,198,90,29,()=>tx(v,x,85,43,white,'PFS','center',174))
 });
 icon('CalendarDays',1698,84,44,mute,2)
 tx(period.replace(/\s/g,''),1743,85,35,'#444453','PFS','left',285)
 box(2054,51,89,68,22,'#f8f9fc',2,'#dedfe8')
 tx('EN',2099,85,32,'#4f4e5e','AVB')
}
function panel(x,w){box(x,483,w,466,40,grad(x,483,x,949,'#ffffff','#fdfdff'),2,'#e4e5ee')}
function plot(data,t){
 panel(56,1353);
 tx('每日销售额',101,544,44,dark,'LT','left');tx('（元）',313,545,32,mute,'PFS','left')
 for(let i=0;i<2;i++){
  let a=1011+i*177;
  group(()=>{if(i)g.setLineDash([10,12]);seg(a,544,a+53,544,8,i?coral:violet)});
  tx(i?'上周':'本周',a+75,545,33,mute,'PFS','left')
 }
 const ceiling=Math.max(1,...data.flat())*1.17;const x=i=>158+i*190,y=n=>889-n*281/ceiling;
 let curves=data.map((v,j)=>{
  let d='M'+x(0)+' '+y(v[0]);
  for(let i=1;i<=6;i++)d+=' C'+(x(i-1)+79)+' '+y(v[i-1])+' '+(x(i)-79)+' '+y(v[i])+' '+x(i)+' '+y(v[i]);
  return d
 })
 for(let i=0;i<4;i++)group(()=>{if(i)g.setLineDash([5,9]);seg(104,889-80*i,1360,889-80*i,2,'#e3e5f2')});
 for(let i=0;i<7;i++)tx('周'+'一二三四五六日'[i],x(i),920,31,mute,'PFS');
 pth(curves[1]+' L1298 889 H158Z',grad(0,620,0,889,'#8f9afa96','#b3bdff54','#b1bcff06'));
 group(()=>{g.setLineDash([14,14]);pth(curves[0],null,6,coral)});
 shadow('#736ce657',16,()=>pth(curves[1],null,10,grad(158,0,1298,0,'#5156da','#7466ec','#6862de','#4954d8')),8);
 for(let i=0;i<7;i++){
  const b=x(i),v=data[1][i],a=y(v);
  circ(b,a,13,white,7,violet);
  tx(num(v),b,a-39,36,'#282351','AVB','center',166,9,'#ffffff')
 }
}
function donut(data,t){
 panel(1437,707);
 tx('销售构成',1485,545,44,dark,'LT','left');
 let total=sum(data[1]),values=[sum(data[1].slice(0,5)),sum(data[1].slice(5))],p=total?values[0]/total:0;
 let a=-Math.PI/2,tau=Math.PI*2,xx=1642,yy=752;
 if(!total)ring(xx,yy,125,0,tau,56,'#ebebf1');
 for(let j=0;j<2;j++){
  let v=total?values[j]/total:0,b=a+tau*v;
  let cc=j?grad(xx-80,yy-110,xx,yy+126,'#ff866b','#ffac5d'):grad(xx+90,yy-70,xx-90,yy+90,'#5256d9','#7d6df3','#9bafff');
  if(v)group(()=>{g.lineCap='butt';const gap=v===1?0:Math.min(.02,(b-a)/5);ring(xx,yy,125,a+gap,b-a-2*gap,56,cc)});
  let h=692+130*j;
  circ(1844,h-17,10,j?'#ff885f':violet)
  tx(j?'周末':'工作日',1868,h-17,32,mute,'PFS','left')
  tx(num(values[j])+' 元',1835,h+33,44,dark,'AVB','left',285)
  a=b;
 }
 tx('工作日',xx,yy-32,31,mute,'PFS')
 tx(total?pct(p*100):'—',xx,yy+24,44,dark,'AVH','center',158)
}
for(const frame of frames){
 const t=speed(frame/19);
 const d=series.map((v,j)=>v.map((k,i)=>Math.round(mix(k,source[0][j][i],t))));
 const q=sum(d[1]),base=sum(d[0]);
 box(0,0,2200,1000,0,grad(0,0,0,1000,'#ffffff','#f7f8fc'))
 header(frame,t);
 metric(0,56,818,(frame<3?'全国':regions[0].name)+' · 本周销售额',q,ratio(q,base),t);
 metric(1,897,612,'上周销售额',base,0,t);
 metric(2,1532,612,'较上周变化',q-base,0,t);
 plot(d,t);
 donut(d,t);
 if(animate)saveImage(frameName(frame),c);
 if(frame===0||frame===20)saveImage(frame?'east.png':'chart.png',c);
}

{
const can=createCanvas(3840,3200);
g=can.getContext('2d');g.lineJoin='round';g.lineCap='round';
const coral='#ee4023',gray='#57555b',black='#161616';
const gl=(x,y,X,Y,colors)=>{let grad=g.createLinearGradient(x,y,X,Y);for(let i of colors)grad.addColorStop(i[0],i[1]);return grad}
const silk=(p,col,start,end,n=160,brightness=.15)=>{
 group(()=>{
 g.fillStyle=col;const r=new Path2D(p);g.fill(r);g.clip(r)
 for (let i=0;i<=n;i++){
  let u=i/n
  g.beginPath()
  const a=start.map((v,k)=>v+(end[k]-v)*u)
  g.moveTo(a[0],a[1]);g.bezierCurveTo(...a.slice(2))
  g.lineWidth=.45+(.5+.5*Math.sin(i*5.3))*1.5
  g.strokeStyle='rgba(255,253,236,'+(brightness*(.67+.36*Math.sin(2.3*i)))+')'
  g.stroke()
 }
 })
}
function texture(){
 box(0,0,1920,1080,0,gl(630,210,1820,871,[[0,'#fffffe'],[.46,'#fff7f2'],[1,'#ffd0b1']]))
 light(1588,910,770,630,'#ff8a5c',.6)
 light(1750,80,610,500,'#ffebdf',.78)
 light(1530,330,490,410,'#fffaf2',.9)
 const a='M755 1110 C1104 755 1510 1010 1288 473 C1240 341 1267 251 1412 113 L1620 -72 L1950 -74 C1508 254 1433 332 1525 563 C1650 865 1410 1114 1025 1180 Z'
 silk(a,gl(1384,108,1580,747,[[0,'#fff2e9'],[.29,'#ffa980'],[.51,'#ff6937'],[.91,'#cf1e0a'],[1,'#fa6830']]),[1297,185,1213,427,1400,599,1336,745],[1641,22,1229,442,1675,558,1493,892],160,.28)
 const b='M938 1137 C1767 844 935 365 1447 105 C1648 3 1838 -56 1990 -105 L1972 154 C1778 174 1351 306 1487 550 C1596 746 1742 828 1381 1132Z'
 silk(b,gl(1361,120,1564,783,[[0,'#ffb799'],[.08,'#ffefe4'],[.34,'#ff9064'],[.53,'#f84c18'],[.8,'#af1d11'],[1,'#fb4923']]),[1394,127,930,477,1724,860,962,1137],[1920,13,758,443,2116,782,1282,1197],152,.22)
 const c='M784 1140 C1099 912 1435 942 1531 588 C1571 438 1577 189 1952 -56 L2030 410 C1758 570 1781 789 1687 936 L1507 1150 Z'
 silk(c,gl(1455,278,1763,678,[[0,'#ffc09d'],[.17,'#ff7541'],[.35,'#f52d10'],[.57,'#fc552c'],[.84,'#ffb283'],[1,'#ffe3ce']]),[1500,676,1594,381,1526,192,1952,-56],[1713,970,1856,801,1760,521,2004,351],135,.23)
 pth('M1430 360 C1254 809 1519 836 1978 723 L1969 1146 L800 1150 C1255 1026 1513 1149 1430 360',gl(1496,641,1708,1048,[[0,'#f54723'],[.26,'#be180d'],[.58,'#fd481e'],[1,'#ffb28b']]))
 const d='M905 1146 C1170 879 1448 621 1969 780 L1967 1096 C1726 1036 1624 955 1402 1143 Z'
 silk(d,gl(1380,694,1371,1090,[[0,'#ffe7d4'],[.27,'#ff976c'],[.57,'#ff4927'],[.94,'#c91607'],[1,'#f35228']]),[905,1146,1170,879,1448,621,1969,780],[1231,1326,1490,964,1575,892,1981,1096],113,.26)
 // 螺旋向上翻折
 const e='M586 1161 C1210 1088 1501 763 1522 434 C1532 283 1550 269 1571 228 C1454 346 1449 423 1450 520 C1446 678 1548 707 1644 787 C1862 998 1756 1117 1732 1197 Z'
 pth(e,gl(1508,391,1542,1104,[[0,'#f44321'],[.39,'#ad0f09'],[.65,'#c51f0a'],[.94,'#ff5722'],[1,'#fec995']]))
 const f='M614 1144 C1201 876 1060 448 1482 145 C1643 30 1802 -22 1972 -76 C1556 161 1525 472 1462 684 C1418 824 1207 1058 876 1157 Z'
 silk(f,gl(1083,461,1429,885,[[0,'#ffcbb0'],[.11,'#fff0df'],[.28,'#ffb795'],[.44,'#ff8a5b'],[.7,'#ff4d28'],[.83,'#ff6232'],[1,'#fff2e5']]),[565,1158,1235,862,974,206,1935,-74],[844,1177,1635,986,1319,350,1957,-73],208,.36)
 const h='M512 1158 C1015 1061 1273 830 1496 474 C1418 672 1366 925 1562 1013 C1702 1074 1883 1019 2100 828 L2106 1311 Z'
 silk(h,gl(1360,689,1535,1102,[[0,'#ff9569'],[.26,'#ff5632'],[.45,'#fc3614'],[.62,'#ff5a2d'],[.79,'#ff9b73'],[1,'#fff6ed']]),[512,1158,1015,1061,1273,830,1496,474],[1424,1448,1431,1011,1252,931,1496,474],185,.12)
}
function logo(){
 pth('M0 32 L0 18 L12 6 L12 32Z M16 32V0H28V32Z M32 32V-5L47 -20V32Z',coral)
}
function header(){
 loc(104,96,0,1.14,logo)
 tx('SALES   /   WEEKLY',188,103,33,black,'AVB','left')
}

function draw(){
 g.setTransform(2,0,0,2,0,0);
 texture();header();
 tx('全国销售周报',98,311,169,black,'LT','left',1054);
 tx(period,109,481,49,gray,'PFS','left',977);
 seg(108,602,184,602,9,coral);
 tx('本周销售额（元）',109,689,46,black,'PFS','left');
 tx(num(total),97,838,186,coral,'AVH','left',944);
 if(change)icon(change>0?'TrendingUp':'TrendingDown',139,981,63,coral,2.5);
 else seg(118,981,163,981,7,coral);
 tx(before&&change?'比上周'+(change>0?'增长 ':'下降 ')+pct(Math.abs(ratio(total,before)),2):change?'上周销售额为零':'与上周持平',199,981,44,black,'PFS','left',804);
}
function save(f,w,h){
 const out=createCanvas(w,h),ctx=out.getContext('2d');
 ctx.imageSmoothingQuality='high';
 ctx.drawImage(can,0,0,w*2,h*2,0,0,w,h);
 saveImage(f,out);
}
draw();save('slides.png',1920,1080);
function report(){
 g.setTransform(2,0,0,2,0,0)
 box(0,0,1200,1600,0,white)
 clip(0,0,1200,608,0,()=>{
   loc(165,-67,0,.626,texture)
   loc(80,74,0,.77,logo)
   tx('SALES   /   WEEKLY',141,80,24,black,'AVB','left')
   tx('全国销售周报',76,212,99,black,'LT','left')
   tx(period,82,314,33,gray,'PFS','left',639)
   tx('本周销售额（元）',82,415,31,black,'PFS','left')
   tx(num(total),74,520,125,coral,'AVH','left',572)
 })
 tx('各地区销售额对比',78,707,51,black,'LT','left')
 tx('单位为元',1120,717,28,gray,'PFM','right')
 const xs=[103,404,628,860,1095]
 function row(i,items,colors,bs=35){
  let y=830+i*86
  if(!i)box(79,y-43,1042,86,4,black)
  else if(i===5)box(79,y-43,1042,86,2,'#fff1e8')
  else if(i>1)seg(79,y-43,1121,y-43,1.5,'#e0e1e2')
  items.forEach((a,j)=>tx(a,xs[j],y,bs,colors[j]||colors[0],j===0||!i?'PFS':'AVB',j===0?'left':'right',[138,156,201,210,214][j]))
 }
 row(0,['地区','本周','上周','增减额','增减幅'],[white],32)

 const stats=regions.map(r=>[r.name,sum(r.current),sum(r.previous)]);
 [...stats,['全国',total,before]].forEach(([name,now,last],i)=>{
   const delta=now-last,col=delta===0?gray:delta>0?coral:'#345c91';
   row(i+1,[name,num(now),num(last),sign(delta)+num(Math.abs(delta)),(last&&delta>0?'+':'')+diff(now,last)],[black,black,i===4?black:gray,col,col]);
 });
 seg(80,1382,80,1535,8,coral);
 const [top,val,old]=stats[0],delta=val-old;
 tx(top+'本周销售额为 '+num(val)+' 元',114,1398,44,black,'LT','left',958);
 tx(top+(delta?'比上周'+(delta>0?'增加 ':'减少 ')+num(Math.abs(delta))+' 元':'与上周持平')+(total?'，占本周全国销售额的 '+pct(val/total*100,2):'')+'。',114,1470,32,gray,'PFM','left',976);
 tx(change?'全国比上周'+(change>0?'增加 ':'减少 ')+num(Math.abs(change))+' 元。':'全国销售额与上周持平。',114,1523,32,gray,'PFM','left',976);
}
report();save('report.png',1200,1600);
}
console.log(JSON.stringify({files,period,national:total,selected:regions[0].name,amount:sum(regions[0].current),target:[900/2200,85/1000]}));


