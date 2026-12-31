"""Read-only FFmpeg checks for a local talking-head edit, using packet presentation times."""
import argparse
import json
import os
import re
import shutil
import subprocess as sp
from fractions import Fraction as Fr
from pathlib import Path


def program(name):
    fn = os.environ.get(name.upper()) or shutil.which(name)
    if not fn:
        for base in (Path.home()/'.local/share/ui-motion-explainer-runtime/bin',
                     Path.home()/'.fangmu-motion/bin', Path('/opt/homebrew/bin'), Path('/usr/local/bin')):
            exe = base / (name+'.exe' if os.name=='nt' else name)
            if exe.is_file() and os.access(exe, os.X_OK):
                fn = exe
                break
    if not fn:
        raise ValueError('缺少 '+name+'，请设置 PATH 或对应的大写环境变量。')
    return str(fn)


def probe(path, *args):
    if not path.is_file():
        raise ValueError("文件不存在 " + str(path))
    return json.loads(sp.check_output([program('ffprobe'), '-hide_banner', '-v', 'error',
                                      *args, '-of', 'json', str(path.resolve())]))


def media(path):
    data = probe(path, '-show_streams', '-show_format')
    v = next((s for s in data['streams'] if s['codec_type'] == 'video'
              and not s.get("disposition", {}).get("attached_pic", 0)), None)
    a = next((s for s in data['streams'] if s['codec_type'] == 'audio'), None)
    if v is None or a is None:
        raise ValueError('口播缺少画面或音轨 ' + str(path))
    wh = (v['width'], v['height'])
    rot = next((s['rotation'] for s in v.get('side_data_list', []) if 'rotation' in s), 0)
    if int(rot) % 180:
        wh = wh[::-1]
    base = Fr(v['time_base'])
    pk = probe(path, '-select_streams', str(v['index']), '-show_packets',
               '-show_entries', 'packet=pts,duration')['packets']
    times = sorted((int(p['pts'])*base, int(p.get('duration',0))*base) for p in pk)
    if not times:
        raise ValueError('空画面 ' + str(path))
    print(path.name, wh, v['codec_name'], v.get('pix_fmt'), v.get('color_space'), v['time_base'],
          len(times), '帧', v.get('avg_frame_rate'), 'fps', a['codec_name'], a['sample_rate'], 'Hz',
          a['channels'], 'ch', data['format'].get('duration'), 's', round(path.stat().st_size/1e6,2), 'MB')
    return v,a,wh,times


def videosha(path,index):
    return sp.check_output([program('ffmpeg'), '-v','error','-nostdin','-i',str(path.resolve()),
                            '-map','0:'+str(index), '-c:v','copy','-f','hash','-hash','sha256','-'])


def measure(path):
    raw = sp.run([program('ffmpeg'),'-hide_banner','-nostdin','-nostats','-xerror','-i',
                  str(path.resolve()),'-map','0:V:0','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose',
                  '-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    summary = raw.rsplit("Summary:",1)[-1]
    vals = []
    for label in ['I:', 'LRA:', 'Peak:']:
        match = re.search(label+r'\s*([+\-.\d]+|-?inf)', summary)
        if not match:
            raise ValueError("响度读数缺失 " + label)
        vals.append(float(match[1]))
    print(f"全片解码通过，综合 {vals[0]} LUFS，LRA {vals[1]} LU，真峰 {vals[2]} dBTP")
    if vals[0] < -14 or vals[0] > -11 or vals[2]>-1:
        print("请复听响度或峰值，勿机械调增益。")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--timeline',type=Path,help='JSON, tick and frames [[sourceIndex, outPts, segmentId, durationTicks], ...]')
    p.add_argument('--audio-only',action='store_true',help='expect identical compressed video stream and timing')
    args=p.parse_args()
    vi,_,wi,src=media(args.source)
    vo,ao,wo,pts=media(args.output)
    if wi != wo:
        raise ValueError('显示尺寸有变，核对本次要求')
    if any(x[0]>=y[0] for x,y in zip(pts,pts[1:])):
        raise ValueError('发现重复显示时间戳')
    print('相邻显示时间差种数（原片/成片）',*(len(set(y[0]-x[0] for x,y in zip(v,v[1:]))) for v in [src,pts]))
    if 'duration' in vo and 'duration' in ao:
        start=float(ao.get('start_time',0))-float(vo.get('start_time',0))
        end=start+float(ao['duration'])-float(vo['duration'])
        print('音频相对视频首尾差值（毫秒）',round(start*1000,2),round(end*1000,2))
        if max(abs(start),abs(end))>.05:
            print('首尾偏差超过 50 ms，复查原片偏移与嘴形。')
    if args.timeline:
        ed=json.loads(args.timeline.read_text(encoding='utf-8'))
        k=int(ed['tick'])
        frames=ed['frames']
        if len(pts)!=len(frames) or k<=0:
            raise ValueError('时间表帧数或时间基不符')
        for i,((pt,d),(j,at,seg,dur)) in enumerate(zip(pts,frames)):
            if not (0<=j<len(src) and pt==Fr(at,k) and d==Fr(dur,k) and d>0):
                raise ValueError('剪后时间表不匹配，帧 '+str(i))
        print('所有视频包的 PTS 和时长匹配剪后时间表。')
    if args.audio_only:
        if src!=pts or videosha(args.source,vi['index'])!=videosha(args.output,vo['index']):
            raise ValueError('画面码流或显示时间改变')
        print('视频码流 SHA-256 和显示时间一致。')
    measure(args.output)


if __name__=='__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, sp.CalledProcessError) as e:
        raise SystemExit('检查失败  '+str(e))

