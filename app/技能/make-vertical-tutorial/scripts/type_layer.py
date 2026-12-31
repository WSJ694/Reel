"""从本机字效库导出可供 Remotion 和 HyperFrames 直接使用的小工程，不调用外部服务。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
from pathlib import Path
import json,argparse,math,shutil,re
LIB=FD.LESSONS
def build(number,path,frames=360,fps=120,params=None,width=960):
    src=LIB/'type-motion.js'
    rules=json.loads((LIB/'type31.json').read_text('utf8'))
    if number<1 or number>len(rules) or frames<2 or fps<1 or fps>240 or width<160 or width%16!=0:raise ValueError('请给 1 到 31 的编号、至少两帧、有效帧率与 16 的整数倍宽度。')
    h=width*9//16;duration=frames/fps
    p={} if params is None else dict(params)
    allowed={'标题','重点','短词','字幕','词组','字点','重音','背景','字色','强调色','暖色','浅色','透明'}
    for key,val in p.items():
        if key not in allowed:raise ValueError('未知设置 '+key)
        if key in ('字色','背景','强调色','暖色') and not re.fullmatch(r'#[\da-fA-F]{6}',str(val)):raise ValueError('颜色使用六位十六进制。')
        if key in ('浅色','透明') and type(val)!=bool:raise ValueError('请用 true 或 false。')
        if key in ('标题','重点','短词','字幕') and (not isinstance(val,str) or not val.strip()):raise ValueError('需要非空文字。')
        if key=='词组' and (not isinstance(val,list) or len(val)!=3 or any(not isinstance(v,str) or not v.strip() for v in val)):raise ValueError('词组为三个可读词。')
        if key in ('字点','重音'):
            if not isinstance(val,list) or not val or any(type(v) not in (int,float) or not 0<=v<1 for v in val) or val!=sorted(val):raise ValueError('字点和重音按 0 到 1 的递增进度提供。')
            if key=='重音' and len(val)!=3:raise ValueError('重音应为三个时点。')
    if number in (16,30) and '字点' in p and len(p['字点'])!=len(p.get('字幕','确定结果后再保存') if number==30 else p.get('短词','空间转场')):raise ValueError('字点数须和文字长度相同，标点和空格也要占位。')
    p.setdefault('透明',True)
    rule=rules[number-1]
    if path.exists():raise ValueError('为保留旧版，请另选新的输出目录。')
    gsap=LIB/'verification/hf-final/gsap.min.js'
    assert src.is_file() and gsap.is_file()
    path.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(src,path/'type-motion.js')
    shutil.copyfile(gsap,path/'gsap.min.js')
    meta={'style':number,'frames':frames,'fps':fps,'width':width,'height':h,'options':p}
    (path/'settings.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    html="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><link rel="icon" href="data:,"><title>@@TITLE@@</title>
<style>*{box-sizing:border-box;margin:0}body,html{background:transparent}canvas{display:block;width:100%;height:100%}</style>
<script src="gsap.min.js"></script><script src="type-motion.js"></script></head>
<body><main style="width:@@W@@px;height:@@H@@px" id="letter" data-composition-id="letter" data-start="0" data-duration="@@D@@" data-width="@@W@@" data-height="@@H@@" data-fps="@@FPS@@"><canvas width="@@W@@" height="@@H@@"></canvas></main>
<script>
const cfg=@@DATA@@,p={value:0},el=document.querySelector('canvas');
const draw=()=>drawLetterMotion(el,cfg.style,Math.min(1,p.value*cfg.frames/(cfg.frames-1)),cfg.options);
const tl=gsap.timeline({paused:true,onUpdate:draw});tl.to(p,{value:1,duration:@@D@@,ease:'none',onUpdate:draw},0);
window.__timelines={letter:tl};draw();if(location.hash==='#play')tl.repeat(-1).play(0);
</script></body></html>"""
    for k,val in {'TITLE':rule['name'],'W':width,'H':h,'FPS':fps,'D':round(duration,10),'DATA':json.dumps(meta,ensure_ascii=False).replace('</','<\\/')}.items():html=html.replace('@@'+k+'@@',str(val))
    (path/'index.html').write_text(html,'utf8')
    (path/'LetterLayer.jsx').write_text("""import React,{useRef,useLayoutEffect} from 'react';
import {useCurrentFrame} from 'remotion';
import './type-motion.js';
import cfg from './settings.json';
export const LetterLayer=({style,options={},frames=cfg.frames})=>{
 const f=useCurrentFrame(),ref=useRef(null);
 useLayoutEffect(()=>{if(ref.current)window.drawLetterMotion(ref.current,cfg.style,Math.min(1,Math.max(0,f/Math.max(1,frames-1))),{...cfg.options,...options})},[f,frames,options]);
 return <canvas ref={ref} width={cfg.width} height={cfg.height} style={{display:'block',width:'100%',height:'auto',...style}}/>;
};
""",'utf8')
    # 交付与字幕计时提示
    (path/'用法.md').write_text(f"""# {rule['name']}

第二课 {rule['time']} 秒。{rule['move']}。适用于{rule['use']}。{rule['avoid']}。

- 这是 {width}×{h} 的横向叠加层，共 {frames} 帧，每秒 {fps} 帧。放在本期确认画幅的主时间线安全区内，不改变主工程画幅。
- 本机预览 [循环播放](index.html#play)。HyperFrames 渲染使用 index.html，由宿主控制时钟。Remotion 在主工程中导入 LetterLayer.jsx，用 Sequence 确定起点和时长。两个入口使用相同的运动函数。
- 示例文字、数字或图形只说明动作，成片前按实物改源码。settings.json 供 Remotion 读取，HyperFrames 的参数写在 index.html。改参数时从同一份 JSON 重新导出两端。按本期实际发音标字点，使用 0 到 1 的归一化进度值。转场和遮罩会覆盖画面，叠加前先检查透明度。
""",'utf8')
    return path
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('number',type=int);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--settings',type=Path)
    ap.add_argument('--frames',type=int,default=360);ap.add_argument('--fps',type=int,default=120);ap.add_argument('--width',type=int,default=960)
    a=ap.parse_args()
    try:print(build(a.number,a.out,a.frames,a.fps,json.loads(a.settings.read_text('utf-8-sig')) if a.settings else None,a.width))
    except (OSError,ValueError,TypeError) as e:ap.error(str(e))
