'use strict'
// Geometry is in logical units; all scene-local times are in seconds.
const path=require('node:path'),fs=require('node:fs')
const {createKit}=require('./paint.cjs')
const {loadImage,createCanvas}=require('./runtime.cjs').canvasLib()
const root=path.resolve(__dirname,'../assets')
async function createStage(canvas,plan,base) {
 const k=createKit(canvas)
 const {g,W,H,X,Y,group,alpha,loc,box,clip,circ,seg,pth,grad,shadow,img,ring,icon,pill,fillImg,
 white,ink,gold,red,clamp,mix,u,s,go,io,out,spring,tilt,enter,leave,
 tx,tw,paper,sideText,wordIn,slashTitle,underline,hiMark,rays,pinMark,shine,caption,hardware}=k;
 const cueRed='#F4433A',coral='#f34b3b',steel='#4b5264',pulse0=a=>Math.exp(-((t-a)**2)/.006);
 const vertical=H>1100;let t=0,S=null,src=null,screen=null,hasSource=false;
 const windowed=(a,b,d=.2)=>s(a,d)*(1-s(b-d,d));
 const images=new Map();
 const read=async name=>{
   const f=path.resolve(base,name)
   if(!fs.statSync(f).isFile()||!/[.](?:png|jpe?g|webp)$/i.test(f))throw Error('请选择本地 PNG、JPG 或 WebP 图片 '+name)
   return loadImage(fs.readFileSync(f))
 }
 for (const shot of plan.scenes) {
   for(const name of [shot.file,shot.after,shot.art,shot.logo,...(shot.images||[]),...(shot.frames||[])])
     if(name&&!images.has(name))images.set(name,await read(name))
 }
 const imageOf=name=>images.get(name)
 const cached={}
 for(let j=0;j<8;j++)for(let a of [-10,-5,0,5,10])
  cached[j+'_'+a]=await loadImage(path.join(root,'icons',j+'_'+a+'.png'))
 const item=(i,v=0)=>cached[(i??0)+'_'+(5*Math.round(clamp(v,-1,1)*2))]
 const track=(tbl,time=t)=>{
   if(time<=tbl[0][0])return tbl[0].slice(1)
   for(let j=1;j<tbl.length;j++){let [b,...right]=tbl[j],[a,...left]=tbl[j-1]
    if(time<=b){let x=clamp((time-a)/(b-a));return right.map((to,i)=>mix(left[i],to,x*x*(3-2*x)))}}
   return tbl.at(-1).slice(1)
 }
 function pointer(x,y,press=[],sz=1,rot=0){
  let r=1;
  for(const a of press){
    const v=u(a,.28);
    if(v>0&&v<1)alpha((1-v)*(1-v),()=>{circ(x,y,10+out(a,.3)*58,null,6-3*v,cueRed)});
    r-=.17*Math.exp(-((t-a)**2)/.0028)
  }
  loc(x,y,rot,sz*r,()=>shadow('#06070B50',9,()=>pth('M0 0 L9 75 L26 56 L43 86 L59 77 L42 48 L68 45 Z',ink,6,white),4))
 }
 function glint(x,y,r,col=white){
  loc(x,y,0,r,()=>pth('M0 -1 Q.09 -.09 1 0 Q.09 .09 0 1 Q-.09 .09 -1 0 Q-.09 -.09 0 -1Z',col))
 }
 function heroWord(v,x,y,sz,mx,c=white,f='AVH',r=-3){
  loc(x,y,tilt(r),1,()=>{
    g.transform(1,0,-.065,1,0,0);
    shadow('#06101996',22,()=>tx(v,0,5,sz,'#0c151c92',f,'center',mx),12);
    tx(v,0,3,sz,'#a8acb7',f,'center',mx);
    const shade=grad(0,-sz*.47,0,sz*.58,'#fff',c,'#d8dce6');
    tx(v,0,0,sz,shade,f,'center',mx)
  })
 }
 function sweep(x,y,w,a,col=red,r=.62){loc(x,y,0,r,()=>underline(0,0,w/r,a,col,1))}
 function placeObj(pic,x,y,w,angle=0){
   loc(x,y,tilt(angle),1,()=>shadow('#0305114c',15,()=>img(pic,-w/2,-w*.4,w,w*.8),10))
 }
 function decor(im,x,y,w,rot=0,sk=0,rd=26){
  const h=w*im.height/im.width;
  loc(x,y,tilt(rot),1,()=>{
    g.transform(1,0,sk,1,0,0);
    shadow('#030310ad',29,()=>box(-w/2-6,-h/2-6,w+12,h+14,rd+6,'#626674'),17);
    box(-w/2-5,-h/2-5,w+10,h+10,rd+5,grad(-w/2,-h/2,w/2,h/2,'#eeefff','#989da8','#f5f6ff','#aeaeb8','#fff'));
    clip(-w/2,-h/2,w,h,rd,()=>img(im,-w/2,-h/2,w,h))
  })
 }
 function check(x,y,a,sz=27){
   enter(a,x,y,()=>{circ(0,0,sz,coral,2,white);icon('Check',0,0,sz*1.26,white,3.15)},.37,5,-11,1.76,.35)
 }
 function gleam(x,y,w,op=1){
  alpha(op,()=>{k.light(x,y,w,3,'#bac8ff',.72);k.light(x,y,w*.24,17,'#eaf6ff',.5);glint(x,y,10)})
 }

 function boldLine(txt,x,y,z,w,ang=-4,col=white){
   loc(x,y,tilt(ang),1,()=>{
    g.transform(1,0,-.058,1,0,0);
    shadow('#0000009c',19,()=>tx(txt,0,9,z,'#171828','LT','center',w),11);
    tx(txt,0,4,z,'#8c94b4','LT','center',w);
    tx(txt,0,1,z,grad(0,-z*.54,0,z*.58,'#ffffff',col,'#e4e6ff'),'LT','center',w)
   })
 }

 function polished(x,y,w,h,rd,colors){
   box(x,y,w,h,rd,grad(x,y,x+w,y+h,...colors),1.8,grad(x,y,x+w,y+h,'#fff','#757a96','#eeeffe','#555966'))
 }
 function silverKey(press,label){
   let depth=press*16;
   box(-242,30,484,111,33,'#0a0b13',2.3,'#1b1c27');
   shadow('#0c0d1790',16,()=>box(-233,25+depth,466,108-depth,28,grad(-233,76,233,76,'#8588a3','#c9ccda','#777b95','#8d92ab','#c7c7d3','#74809d')),6);
   polished(-230,17+depth,460,93,24,['#ffffff','#f7f7fd','#dee0ef','#f2f4fe']);
   box(-223,21+depth,446,83,20,null,1.4,'#ffffffd0');
   tx(label,25,65+depth,49,ink,'LT','center',320);
   
 }

 function flick(a,d,left=false,op=.59){
   const r=u(a,d);
   if(!r||r>=1)return;
   let xx=1550-1760*r;
   alpha(op*Math.sin(Math.PI*r),()=>loc(left?1320-xx:xx,354,tilt(left?-14:14),1,()=>{
     k.light(0,0,235,807,'#d7deff',.76);
     k.light(15,0,13,854,'#fff2ea',.94);
     for(let i=0;i<6;i++)seg(i*12,-656,i*12,665,1.3,'#f6f7ff6c');
     gleam(14,-181,124,.93);
   }))
 }

 function panel(im,x,y,w,r=0,sk=0,rd=19){
   const h=w*im.height/im.width;
   loc(x,y,tilt(r),1,()=>{
     g.transform(1,0,sk,1,0,0);
     shadow('#00000c93',28,()=>box(-w/2,-h/2,w,h,rd,'#606379'),15);
     box(-w/2-1.6,-h/2-1.4,w+3.2,h+3.1,rd+1,grad(0,-h/2,0,h/2,'#fbfcff','#fcfcff','#787984'));
     clip(-w/2,-h/2,w,h,rd,()=>img(im,-w/2,-h/2,w,h));
   })
 }

 function bg(){
  box(0,0,W,H,0,grad(0,0,W,H,'#151724','#080910','#191a26'));
  k.light(130+120*Math.sin(t),H*.74,771,H*.64,'#423e70',.45);
  k.light(1141,H*.36,780,H*.71,'#33304d',.42)
  loc(668,Y,tilt(-15),1,()=>{
    for(let i=0;i<16;i++){g.beginPath();g.ellipse(0,113,1240,260+12*i,0,0,Math.PI*2);g.lineWidth=1;g.strokeStyle='#c9ceff12';g.stroke()}
  })
 }
 function sceneFX(){box(0,0,W,742.5,0,'#0d0f1d')}
 function pane(pic,x,y,w,h,rot=0,rd=15) {
  panel(pic,x,y,Math.min(w,h*pic.width/pic.height),rot,0,rd)
 }
 function fit(src,x,y,w,h,fx=.5,fy=.5,zoom=1){
  const z=Math.max(w/src.width,h/src.height)*zoom,ww=src.width*z,hh=src.height*z
  const l=clamp(x-ww*fx,x+w/2-ww,x-w/2),top=clamp(y-hh*fy,y+h/2-hh,y-h/2);
  img(src,l,top,ww,hh)
 }
 function host(p=0){
  if(!hasSource)return
  const [fx,fy]=S.face||plan.face||[.5,.32]
  let radius=vertical?117:67,x=mix(X,vertical?1117:1192,p),y=mix(Y,vertical?193:82,p)
  let w=mix(W,2*radius,p),h=mix(H,2*radius,p),r=radius*Math.sqrt(p)
  const z=1+(1-p)*((S.push??.043)*out(0,Math.min(1,S.end-S.start))+.017)+(S.close??.12)*p
  if(p>.08)shadow('#01010f80',18,()=>box(x-w/2,y-h/2,w,h,r,ink),11)
  clip(x-w/2,y-h/2,w,h,r,()=>{
    const full=Math.max(w/src.width,h/src.height)*z
    const small=radius*2/(src.height*(S.crop??plan.crop??.6))
    const scale=Math.max(full,mix(full,small,p))
    const fw=src.width*scale,fh=src.height*scale
    img(src,clamp(x-fw*mix(.5,fx,p),x+w*.5-fw,x-w*.5),clamp(y-fh*mix(.5,fy,p),y+h*.5-fh,y-h*.5),fw,fh)
  })
  if(p>.01)alpha(p,()=>box(x-w/2-1,y-h/2-1,w+2,h+2,r+1,null,3,grad(x-w/2,y-h/2,x+w/2,y+h/2,'#fff','#9ea0b8','#3b3d46','#fff')))
 }
 function badge(x,y,pic,label,sz=1){
  loc(x,y,tilt(-3),sz,()=>{
   paper(-233,-55,466,110,22);if(pic)placeObj(pic,-169,-4,116)
   tx(label,pic?52:0,0,55,ink,'LT','center',pic?330:416);glint(239,-35,17)
  })
 }
 function shadeTag(label,x,y,z=23){
    const w=tw(label,z,'PFS')+34
    box(x-w/2,y-z*.83,w,z*1.66,13,'#0a0a13ce',1,'#ffffff1d')
    tx(label,x,y,z,white,'PFS')
 }
 function sheet(x,y,w){
   loc(x,y,0,w/431,()=>{
    paper(-215,-134,430,268,14)
    box(-196,-116,29,29,7,'#374578');icon('Plus',-181,-102,21,white,2.6)
    tx(S.input,-153,-101,25,ink,'PFS','left',337)
    for(let i=0;i<3;i++){
     box(-196,-70+i*47,392,41,6,i?'#eceef5':'#292d3d')
     const line=S.rows?.[i]||''
     if(line)tx(line,0,-49+i*47,21,i?ink:white,'PFS','center',353)
     else for(let j=0;j<3;j++)box(-177+128*j,-53+i*47,96-6*j,8,4,i?'#c8cedb':'#e4e6f0')
    }
   })
 }

function opening(){
   const [national,east,report,cover]=S.images.map(imageOf)
   const logo=S.logo?imageOf(S.logo):null
   if(t<2.72){
    const press=pulse0(.24),split=s(2.346,.226),v=1-s(2.495,.057),run=s(.23,.44),zoom=s(1.04,.27);
    const pics=[national,cover,report,east,cover,east,report,national];
    alpha(v,()=>{
     if(!vertical)sceneFX(0);
     const rail=()=>loc(X,359,tilt(-11+4*Math.sin(3*t)),1+.047*press+.15*zoom,()=>{
      for(let i=-1;i<=1;i++)for(let j=-6;j<=6;j++){
       let shift=(i===0?-1:1)*(105+116*t+193*out(.19,.8)+290*zoom+155*s(1.81,.48));
       let xx=shift+456*j;if(Math.abs(xx)>1160)continue;
       const pic=pics[(16+i*3+j)%8];
       fillImg(pic,xx-217,i*246-112,434,224,16)
      }
     });
     if(vertical){clip(0,-172,W,1087,0,rail);box(0,-H,W,H*2,0,grad(0,-174,0,917,'#0e0f1aff','#151623bf','#090816c6','#17172cbe','#10101cff'))}else{rail();box(0,0,W,H,0,grad(0,0,0,H,'#050614bd','#070815cf','#060819c9','#080c18ae','#161528af'))}
     k.light(268,317,609,486,'#070710',.92);
     k.light(1058,193,508,483,'#9586ed',.37);
    });
    if(t<1.34){
     const disappear=s(.99,.253);
     alpha(1-disappear,()=>loc(311-662*disappear,316-45*disappear,tilt(-4),.985+u(0,1.3)*.057,()=>{
       boldLine(S.title[0],0,-93,146,454,0);
       boldLine(S.title[1],0,79+35*(1-out(-.038,.42)),132,519,0);
       sweep(-249,170,494,-.036,red,1.41);
       glint(239,-154,21);glint(260,-136,8,'#ff9384');
       gleam(-238+450*u(.12,.84),170,101,.73*Math.sin(Math.PI*u(.12,.84)));
     }));
     const ox=940,oy=339+97*run+233*zoom,ang=-8+9*run-9*zoom;
     alpha(1-s(1.04,.24),()=>loc(ox,oy,tilt(ang),1.046-.045*run+.44*zoom+.024*press,()=>{
       g.transform(1,0,.039-run*.055,1,0,0);
       k.light(0,-69,482,447,'#aeb9ff',.28+.22*run);
       shadow('#030513a0',39,()=>box(-284,-85,568,290,54,'#191a2a'),35);
       polished(-284,-86,568,284,54,['#171624','#5d6074','#1c1e2b','#393d49','#8c8e9d','#161725']);
       polished(-282,-97,564,275,55,['#b5bcd1','#4d516b','#333544','#262735','#575b71']);
       box(-276,-91,552,263,52,null,1.6,'#ffffff57');
       box(-254,-63,508,61,21,'#10111b',1.9,'#caceff62');
       box(-236,-44,472,28,12,'#080812');
       clip(-490,-501,980,474,0,()=>{
         if(t<.44){
          let dh=7-158*s(.22,.19);
          sheet(0,-27-dh,431,0);
         }
         for(let i=0;i<3;i++){
           let e=spring(.343+i*.056,.62);if(e<=0)continue;
           let [im,dx,yy,c,r]=[[report,-181,-190,178,-17],[cover,111,-207,369,13],[national,-20,-127,482,-6]][i];
           let w=c*(.41+.59*e);
           pane(im,dx*e,125+(yy-125)*e,w,(i===0?259:i===1?217:238)*(.41+.59*e),r*e,i?11:6);
         }
         box(-265,-75,530,49,0,grad(0,-75,0,-26,'#14152900','#0d0d2254'));
       });
       seg(-237,-26,237,-26,3,grad(-238,-22,232,-22,'#8686e5','#eff0ff','#a1a7dc'));
       silverKey(press,S.button);
       if(logo)img(logo,-176,32+16*press,66,66);else{glint(-145,64+16*press,28,ink);glint(-119,46+16*press,11,ink)}
       if(t>.28&&t<.84)gleam(-222+439*out(.28,.56),-26,103,.96);
       if(t>.73)check(217,-141,.738,41);
       alpha(1-s(.299,.155),()=>pointer(...track([[0,229,171],[.186,134,73],[.24,134,83],[.52,255,138]]),[.24],1.01,-.09));
     }))
    }
    const p=out(1.68,.307),q=s(1.325,.201),pop=spring(1.896,.513);
    if(t>=1.006&&t<2.703){
     const b=S.frames?imageOf(S.frames[Math.round(p*(S.frames.length-1))]):p<.45?national:east;
     const [cx,cy,w,r]=track([[1.006,915,281,476,-5],[1.218,662,327,1145,-2],[1.261,641,329,1140,-3],[1.53,936,375,643,4],[1.891,931,372,667,4],[2.386,933,387,654,5],[2.586,1656,445,576,10]]);
     const step=windowed(1.02,2.612,.107);
     alpha(step,()=>decor(b,cx,cy,Math.min(w,w*.48*b.width/b.height),r,-.023,19));
     alpha(q*(1-split),()=>loc(325-730*split-590*(1-q),320+20*(1-q),tilt(-4),.8+.2*q+.025*pulse0(1.68),()=>{
       boldLine(S.action,0,-136,102,526,0);
       sweep(-187,-75,389,1.409,red,1.05);glint(-257,-183,16);
       loc(0,102,0,1,()=>{
        shadow('#090411c0',28,()=>box(-268,-119,536,233,30,'#a5a7b6'),20);
        polished(-268,-126,536,235,32,['#ffffff','#f4f5fc','#ffffff','#e7e9fa']);
        const u2=s(1.68,.191);
        box(-235,-93,469,166,22,'#e6e7ef',2,'#dadce8');
        shadow('#0b0b1348',13,()=>box(-231+232*u2,-89+8*pulse0(1.68),229,157-8*pulse0(1.68),20,grad(-220,-85,119,90,'#38394a','#111119')),8);
        const drawType=co=>S.choices.forEach((str,i)=>tx(str,-115+231*i,-9,77,co,'LT','center',201));
        drawType(ink);clip(-231+232*u2,-89+8*pulse0(1.68),229,157-8*pulse0(1.68),20,()=>drawType(white));
        alpha(1-s(1.85,.18),()=>pointer(...track([[1.24,262,166],[1.632,126,11],[1.737,126,18],[2,201,101]]),[1.68],1.05,-.09))
       })
     }));
     if(t>1.375){
       const ob=item(S.icon??4,.9-1.75*s(1.44,.93));
       alpha(windowed(1.37,2.64,.18),()=>enter(1.38,1135+397*split,191-129*split,()=>placeObj(ob,0,0,227,5-17*p),.53,57,-87,.43,.36))
     }
     if(t>1.89){
      let x=mix(759,914,pop)+582*split,y=mix(322,390,pop);
      alpha(1-split,()=>{
       k.light(x,y,442,195,'#f38a65',.34*pop);
       loc(x,y,tilt(-6+4*pop),.29+.771*pop,()=>{
         shadow('#08071192',28,()=>box(-274,-104,548,218,31,'#ac9c9b'),19);
         clip(-274,-109,548,218,29,()=>{
          
          box(-275,-110,550,222,0,grad(-274,-91,274,117,'#fffdfb','#ffefe3','#ffccac'));
          tx(S.label,-223,-61,34,'#812f1d','LT','left',379);tx(S.result,-225,35,102,'#bb3420','AVH','left',462);
         });box(-274,-109,548,218,29,null,3.4,'#fffaff');
         check(223,-58,2.004,27);
       })
      })
     }
     flick(1.018,.273,false,.48)
    }
   }

   if(t>=2.405&&t<3.782){
    const a=s(2.526,.152)*(1-s(3.56,.18)),off=s(3.422,.292);
    flick(2.385,.31,true,.495);
    alpha(a,()=>{
      if(!vertical)box(0,0,W,H,0,grad(0,0,1320,0,'#06071389','#06071021','#03000a00','#0808162b','#07081488'));
      k.light(239,425,333,314,'#ff9474',.27);k.light(1077,401,332,342,'#8693ff',.33);
      loc(X,172-148*off,tilt(-2),.7+.30*spring(2.463,.54),()=>{
       heroWord(S.question[0],-402,-2,137,448,white,'LT',0);
       heroWord(S.question[1],407,34,163,451,white,'LT',0);sweep(209,130,322,2.76,red,1.18);
      })
    });
    
    const l=item(S.secondIcon??6,.8-1.5*s(2.54,.89)),r=item(S.icon??4,-.92+1.86*s(2.52,.93));
    alpha(a,()=>{
      let el=1-spring(2.536,.64),er=1-spring(2.55,.64);
      let lx=255-544*(el+off),rx=1057+531*(er+off);
      pane(cover,lx,415+147*off,425,257,-7-10*el);
      pane(east,rx,428+173*off,463,250,7+13*er);
      enter(2.66,lx-123,512,()=>placeObj(l,0,0,174,-7),.47,-158,56,.46,-.21);
      enter(2.65,rx+118,336,()=>placeObj(r,0,0,168,5),.48,152,47,.42,.19);
      if(t>2.77)enter(2.77,lx+129,498,()=>pane(report,0,0,169,204,5,7),.5,-30,153,.5,.25);
      check(rx+151,508,3.013,27)
    })
   }

   if(!hasSource&&t>=2.5)alpha(windowed(2.51,3.743,.2),()=>loc(X,328,tilt(-5),1,()=>{
     placeObj(item(S.icon??4,Math.sin(t*5)),0,0,330);
     gleam(0,147,128,.79)
   }))
   if(t>=3.528&&S.brand){
    let inP=s(3.57,.195),rk=s(4.41,.4),off=s(5.40,.29);
    const z=(1-off)*inP;
    alpha(z,()=>{
     if(!vertical)box(0,0,W,742,0,grad(0,0,0,742,'#05040f99','#12101d09','#09081209','#0505134d'));
     badge(268-110*(1-inP),157-105*off,logo||item(S.secondIcon??6),S.brand,.958)
     enter(3.81,1052,184-100*off,()=>{heroWord(S.count,-119,-18,213,173,white,'AVH');heroWord(S.unit,85,24,92,237,white,'LT');sweep(-31,98,218,4.02,red,.93)},.56,160,-70,.36,-.17)
     if(!hasSource)enter(3.69,660,275,()=>placeObj(item(S.icon??4,Math.sin(4*t)),0,0,327,-4),.541,0,110,.4,.18)
    })
    const icons=S.icons||[0,1,2,3,4,5,6,7]
    for(let n=0;n<icons.length;n++){
      const i=icons[n],j=Math.floor(n/2),d=n%2===0?-1:1;
      const delay=3.638+(3-j)*.095+(d===1?.052:0),rise=spring(delay,.688);
      const q=s(5.31+j*.041,.32),xx=X+d*((icons.length<=4?441:546)-j*128+624*q-147*(1-rise)),yy=360+21*j+10*j*j-11*rk;
      const w=128+j*4,sc=.78+.22*rise;
      const ob=item(i,Math.sin((t-delay)*4.2-1.66)*.889);
      alpha(z*(1-q),()=>loc(xx,yy+(1-rise)*416+q*100,tilt(d*(-21+j*12+15*(1-rise))),sc,()=>{
        shadow('#100f247e',16,()=>box(-w/2,-w/2,w,w+10,33,'#8a8e9f'),9);
        polished(-w/2,-w/2-1,w,w+5,33,['#ffffff','#ececf4','#f9f9ff','#cfd1df']);
        box(-w/2+5,-w/2+5,w-10,w-8,28,null,1.2,white);
        placeObj(ob,0,-3,1.14*w,0)
      }))
    }
   }

 }


 function subtitle(row,now){
  if(!row)return
  const z=clamp((H/742)**.72*.595,.56,1.04)*(plan.captionScale??1);
  let line=row[2].replace(/\s*\n\s*/g,' ')
  const y=H*(plan.baseline??(vertical?.798:.89))
  loc(X,y,0,z,()=>{g.translate(-X,0);caption(line,t-(now-row[0]),false,0)})
 }
 function presenter(len){
  if(!S.title&&!S.word)return
  const left=S.side==='left',x=vertical?X:!hasSource?X:left?257:1052;
  const z=vertical?1.54:hasSource?1:1.125,center=vertical?H*.59:330
  let a=windowed(-.041,len,Math.min(.18,len/5)),end=s(len-.24,.24)
  const ob=S.art?imageOf(S.art):item(S.icon,Math.sin(4*t-1))
  alpha(a,()=>loc(x+(left?-1:1)*end*154,center+130*end,0,z,()=>{
    const side=S.side==='left'?-1:1
    if(S.kind==='chapter'){
     enter(-.075,0,-144,()=>{
       if(S.number)heroWord(S.number,-93,-18,176,212,white,'AVH',0)
       pane(ob,S.number?116:0,-17,S.number?187:S.art?311:215,178,4-out(-.1,.63)*11,14)
     },.54,138*side,-30,.39,-.45)
     enter(.062,0,0,()=>badge(0,0,null,S.title),.47,114*side,35,.71,.06)
     wordIn(.236,S.word||'',0,131,57,'LT',436,white,87*side);
     if(S.word)sweep(-128,178,286,.517,red,.63)
    }else{
     if(S.art)enter(-.04,0,-113,()=>pane(ob,0,0,421,251,-6),.452,143*side,-48,.65,-.173)
     if(S.title)enter(-.062,0,S.art?92:-135,()=>badge(0,0,S.icon!=null&&!S.art?ob:null,S.title),.52,124*side,69,.65,.166)
     if(S.word){wordIn(.122,S.word,0,S.art?211:S.title?2:-76,82,'LT',445,white,147*side);sweep(-161,S.art?266:S.title?70:-16,320,.35,red,.83)}
    }
  }))
 }
 function heading(){
   const y=vertical?181:65,z=vertical?1.48:1
   loc(64,y,0,z,()=>{
    let left=0
    if(S.number){tx(S.number,0,1,47,gold,'AVH','left',99);left=tw(S.number,47,'AVH')+18}
    tx(S.title||'',left,0,45,white,'LT','left',vertical?479:635)
   });
   const tag=S.tag||(S.kind==='screen'?'录屏':S.kind==='recap'?'':'操作示意')
   if(tag)tx(tag,vertical?69:hasSource?1091:1235,vertical?286:73,vertical?33:22,'#e1e1ed','PFS',vertical?'left':'right',vertical?700:298)
 }
 function prompt(len){
   const list=S.lines, total=list.join('').length
   const v=u(.15,S.typing??Math.max(.4,len-.69)),num=Math.floor(total*(.51*v+.49*v*v*(3-2*v)))
   const has=S.art||S.icon!=null
   const w=has&&!vertical?756:1020, h=215+list.length*65
   const x=has&&!vertical?455:X,y=vertical?H*.35+65:360,sz=vertical?1.13:1
   enter(-.04,x,y,()=>{
    loc(0,0,tilt(-1.6*(1-out(0,.43))),sz,()=>{
     hardware(-w/2,-h/2,w,h,29);clip(-w/2,-h/2,w,h,29,()=>{
      box(-w/2,-h/2,w,h,0,white);box(-w/2,-h/2,w,83,0,'#f2f3f7')
      const x0=-w/2+36,yy=-h/2+44
      if(S.logo)img(imageOf(S.logo),x0,yy-23,46,46)
      else glint(x0+20,yy,20,ink)
      tx(S.app||'输入内容',x0+59,yy,36,ink,'LT','left',w-221)
      for(let i=0;i<3;i++)circ(w/2-45-i*21,yy,5,'#a8a9b4')
      let offset=0
      const z=Math.min(46,(w-85)/Math.max(1,...list.map(l=>tw(l,46,'PFS')))*46)
      list.forEach((l,j)=>{
       const text=l.slice(0,Math.max(0,num-offset)),y0=-h/2+145+67*j;
       tx(text,x0,y0,z,ink,'PFS','left')
       if(num>=offset&&(num<offset+l.length||(num===total&&j===list.length-1&&t%1<.55)))
         box(x0+tw(text,z,'PFS')+4,y0-z/2,3.32,z,1,coral)
       offset+=l.length
      })
      circ(w/2-64,h/2-58,31,ink);icon('ArrowUp',w/2-64,h/2-58,37,white,2.5)
      icon('Plus',x0+18,h/2-58,36,steel)
      if(S.input){box(x0+58,h/2-85,330,55,14,'#eff0fa');tx(S.input,x0+222,h/2-58,26,ink,'PFS','center',288)}
     })
    })
   },.528,-240,52,.82,.16)
   if(has)enter(.26,vertical?X:1066,vertical?H*.62:356,()=>{
     const a=vertical?786:403
     if(S.art)pane(imageOf(S.art),0,0,a,vertical?H*.235:407,5)
     if(S.icon!=null)placeObj(item(S.icon,.85*Math.sin(t*2)),S.art?a*.233:0,S.art?89:0,S.art?a*.54:a,-8)
   },.652,189,219,.43,-.23)
 }
 function screenShot(len){
    const im=screen||imageOf(S.file),second=imageOf(S.after),click=S.click??len*.46;
    const portrait=vertical&&im.height>=im.width
    const h=vertical?H*.50:458,w=Math.min(vertical?1158:1094,h*im.width/im.height),hh=w*im.height/im.width
    const cy=vertical?H*.465:362
    const [x,y]=S.target||[.5,.5],px=x*w,py=y*hh;
    const q=windowed(click-.92,click+.77,.492),z=1+q*((S.zoom??1)-1)
    const xx=clamp((w/2-px)*z,-w*(z-1)/2,w*(z-1)/2)
    const yy=clamp((hh/2-py)*z,-hh*(z-1)/2,hh*(z-1)/2)
    const rx=(px-w/2)*z+xx,ry=(py-hh/2)*z+yy
    const dist=S.ring||[.132,.137]
    const p=out(-.044,.522),m=clamp((t-click)/.59)
    loc(X+126*(1-p),cy+78*(1-p),tilt(3*(1-p)),.84+.16*p,()=>{
     hardware(-w/2,-hh/2,w,hh,22)
     clip(-w/2,-hh/2,w,hh,22,()=>{
       loc(xx,yy,0,z,()=>{
         if(S.frames&&m>0){
            const frame=imageOf(S.frames[Math.round(m*(S.frames.length-1))])
            img(frame,-w/2,-hh/2,w,hh)
         }else{
           img(im,-w/2,-hh/2,w,hh)
           if(second&&t>=click+.039)img(second,-w/2,-hh/2,w,hh)
         }
       })
     })
     if(S.target){
      alpha(windowed(click-.63,click+.537,.178),()=>loc(rx,ry,0,.75,()=>pinMark(0,0,w*z*dist[0]/.75,hh*z*dist[1]/.75,click-.56,-2)))
      if(S.pointer!==false)alpha(windowed(click-.82,click+.526,.191),()=>{
        const move=(1-s(click-.743,.715))+.45*s(click+.16,.42)
        pointer(rx+(x>.64?-171:171)*move,ry+(y<.5?122:-122)*move,S.hover?[]:[click],.742,-.157)
      })
     }
     if(S.highlight&&t>click+.322){
       const [ax,ay,aw]=S.highlight
       alpha(windowed(click+.322,len,.289),()=>sweep((ax-.5)*w*z+xx,(ay-.5)*hh*z+yy,aw*w*z,click+.431,red,.824))
     }
    })
    if(S.result){
      const dx=S.resultSide==='left'?-1:1
      const oy=vertical?Math.min(H*.71,cy+hh/2+104):512
      enter(click+.544,X+(vertical?0:dx*301),oy,()=>loc(0,0,tilt(-4),vertical?1.25:1,()=>{
        const c=S.label?143:103
        paper(-199,-c/2,398,c,23)
        if(S.label)tx(S.label,0,-38,26,steel,'PFS','center',326)
        tx(S.result,0,S.label?19:0,58,coral,'AVH','center',344)
        check(183,-c/2+9,click+.753,24)
      }),.492,55*dx,64,.42,.32)
    }
 }
 function recap(len){
   const list=S.rows,cols=list.length>4&&!vertical?2:1,rows=Math.ceil(list.length/cols)
   const w=cols===1?(vertical?1074:941):1120,step=vertical?Math.min(156,H*.52/rows):Math.min(112,444/rows);
   const hh=step*rows+20,y=vertical?H*.474:359;
   enter(-.1,X,y,()=>{
     paper(-w/2,-hh/2,w,hh,31)
     if(cols>1)seg(0,-hh/2+30,0,hh/2-30,2,'#e2e4ed')
     list.forEach((l,i)=>{
       const j=i%rows,col=Math.floor(i/rows),left=-w/2+col*w/cols,mid=step*(j-(rows-1)/2)
       const a=.116+i*Math.min(.31,len*.5/list.length)
       const hi=windowed(a,a+.49,.12)
       const z=step/106
       alpha(hi,()=>box(left+12,mid-step*.461,w/cols-24,step*.922,18,'#fff1c9'))
       alpha(.32+.68*out(a,.32),()=>{
        if(j)seg(left+34,mid-step*.5,left+w/cols-33,mid-step*.5,1.1,'#dddded')
        placeObj(item(l[2]??i%8),left+65*z,mid,108*z*(1+.08*hi))
        tx(l[0],left+126*z,mid,39*z,ink,'LT','left',w/cols*.42)
        tx(l[1],left+w/cols-31,mid,32*z,steel,'PFS','right',w/cols*.274)
       })
     })
   },.549,44,102,.726,.039)
 }
 function draw(now,face,ui,sub){
   S=plan.scenes.find(c=>now>=c.start&&now<c.end)||{kind:'talk',start:0,end:plan.duration};
   hasSource=Boolean(face);src=face;screen=ui;
   const len=S.end-S.start;t=now-S.start
   if(S.kind==='hook')t*=(S.brand?5.72:3.75)/len
   k.frame(t);g.clearRect(0,0,W,H);bg();
   if(S.kind==='hook'){
     host()
     if(vertical){
       if(t<2.54){bg();k.light(399,H*.33,744,811,'#3f436b',.44)}
       const v=.45+.143*s(2.45,.223)
       loc(0,H*v-371.25,0,1,()=>opening())
       if(t<2.48){
        badge(X,H*.167,S.logo?imageOf(S.logo):item(S.icon??4),S.brand||S.input,1.53)
        shadeTag(S.tag||'操作示意',X,H*.718,41)
       }
     }else{
       opening();
       if(t<2.45)alpha(1-s(2.24,.18),()=>shadeTag(S.tag||'操作示意',1204,50,20))
     }
   }else if(S.kind==='chapter'||S.kind==='talk'){
     host();presenter(len)
   }else{
     const stage=c=>c&&['demo','prompt','recap','screen'].includes(c.kind)
     const idx=plan.scenes.indexOf(S),prev=plan.scenes[idx-1],next=plan.scenes[idx+1],d=Math.min(.364,len*.23)
     const p=(stage(prev)&&Math.abs(prev.end-S.start)<.0001?1:s(0,d))*(stage(next)&&Math.abs(next.start-S.end)<.0001?1:1-s(len-d,d))
     alpha(hasSource?p:1,()=>{
      heading()
      if(S.kind==='prompt')prompt(len)
      if(S.kind==='demo'||S.kind==='screen')screenShot(len)
      if(S.kind==='recap')recap(len)
     })
     host(p)
   }
   subtitle(sub,now)
   return canvas
 }
 return draw
}
module.exports={createStage}

