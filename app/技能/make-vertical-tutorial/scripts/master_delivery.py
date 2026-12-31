"""本机成片编码与技术复核。只接收有权使用的干净母版或原始帧。"""
import sys as _fd_sys
from pathlib import Path as _fd_Path
_fd_sys.path.insert(0,str(_fd_Path(__file__).resolve().parent))
import fd_paths as FD
import argparse,json,re,subprocess,sys,os
from pathlib import Path
from fractions import Fraction
from uuid import uuid4
import supervision as sv

def need(ok,why):
    if not ok:raise ValueError("交付 · "+why)
def run(args):
    p=subprocess.run(list(map(str,args)),capture_output=True)
    need(p.returncode==0 and not p.stderr.strip(),p.stderr.decode("utf-8","replace")[-500:] or "外部工具执行失败。")
    return p.stdout
def streams(p):
    return json.loads(run(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-show_streams","-show_format","-of","json",p]))
def get(data,typ):
    found=[s for s in data["streams"] if s["codec_type"]==typ and not s.get('disposition',{}).get('attached_pic')]
    need(len(found)==1,"需要一个独立的"+("画面" if typ=="video" else "声音")+"流。")
    return found[0]
def cadence(p,v,ratio=None):
    size=(v['width'],v['height'])
    need(size in sv.SIZES.values() and (not ratio or size==sv.SIZES[ratio]),"画幅未对齐，拒绝缩放。")
    need(not any(int(z.get("rotation",0))%180 for z in v.get("side_data_list",[])),"先确认并校正画面方向。")
    packets=json.loads(run(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","V:0","-show_entries","packet=pts","-of","json",p]))
    return sv.check_intervals(v,packets["packets"],120)
def verify(p,ratio=None,decode=True):
    p=Path(p).resolve()
    d=streams(p)
    v,a=get(d,"video"),get(d,"audio")
    need(p.suffix.lower()==".mp4" and "mp4" in d["format"]["format_name"] and d["format"].get("tags",{}).get("major_brand","").strip()!="qt","容器应为 MP4。")
    need(v["codec_name"]=="hevc" and a["codec_name"]=="aac","须用 HEVC/H.265 视频和 AAC 音频，当前是 "+v["codec_name"]+" 和 "+a["codec_name"]+"。")
    n=cadence(p,v,ratio)
    need(abs(float(a.get("duration",-1))-n/120)<=0.05 and abs(float(a.get("start_time",0))-float(v.get("start_time",0)))<=0.05,"音画起点或长度相差超过 50 毫秒，须复查。")
    if decode:run(["ffmpeg","-nostdin","-xerror","-v","error","-protocol_whitelist","file,pipe","-i",p,"-map","0:V:0","-map","0:a:0","-f","null","-"])
    return {"尺寸":[v["width"],v["height"]],"视频":v["codec_name"],"标记":v["codec_tag_string"],"音频":a["codec_name"],"采样率":a["sample_rate"],"声道":a["channels"],"逐帧时间戳核对":n,"恒定帧率":120,"秒":n/120,"完整解码":decode}
def sequence(pattern,start):
    p=Path(pattern).resolve()
    token=re.search(r"%0?(\d*)d",p.name)
    need(token and p.suffix.lower()==".png","序列应为带编号的 PNG，例如 frame_%06d.png。")
    rx=re.compile(re.escape(p.name[:token.start()])+r"(\d+)"+re.escape(p.name[token.end():]))
    nums=sorted(int(m[1]) for q in p.parent.iterdir() if (m:=rx.fullmatch(q.name)))
    need(nums and nums==list(range(start,start+len(nums))) and all((p.parent/(p.name%i)).is_file() for i in nums),"帧序列起点、位数或连续性有误。")
    return ["-framerate","120","-start_number",str(start),"-i",str(p)],len(nums)
def encode(x):
    dst=x.out.resolve()
    need(not dst.exists() and dst.suffix.lower()==".mp4","输出须为新 MP4，保留已有版本。")
    need(x.clean,"先核验母版授权和无水印情况。")
    cmd=["ffmpeg","-nostdin","-xerror","-v","error","-n"]
    if x.base:
        args,n=sequence(x.base,x.first)
        cmd+=args
        need(x.audio,"帧序列需要最终混音轨。")
    else:
        need(not x.overlay,"透明叠加仅适用于帧序列。")
        d=streams(x.master)
        n=cadence(x.master,get(d,"video"),x.ratio)
        cmd+=["-i",str(x.master)]
    if x.overlay:
        args,m=sequence(x.overlay,x.overlay_first)
        need(n==m,"双轨帧数不同，拒绝重复尾帧。")
        cmd+=args
        for pattern,idx in ((x.base,x.first),(x.overlay,x.overlay_first)):
            f=Path(pattern)
            st=get(streams(f.parent/(f.name%idx)),"video")
            need((st["width"],st["height"])==sv.SIZES[x.ratio],"叠加图层与确认画幅不一致。")
        cmd+=["-filter_complex","[0:v][1:v]overlay=shortest=1:format=rgb,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"]
    elif x.base:
        cmd+=["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"]
    if x.audio:
        cmd+=["-i",str(x.audio)]
    ai=(2 if x.overlay else 1) if x.audio else 0
    tmp=dst.with_name(dst.stem+"."+uuid4().hex[:8]+".pending.mp4")
    dst.parent.mkdir(parents=True,exist_ok=True)
    cmd+=["-map","[v]" if x.overlay else "0:V:0","-map",str(ai)+":a:0","-fps_mode","passthrough","-c:v","libx265","-preset","fast","-crf","14","-x265-params","pools=4:frame-threads=2:log-level=error","-tag:v","hvc1"]
    if x.base:cmd+=["-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709"]
    cmd+=["-c:a","copy"] if not x.audio and get(d,"audio")["codec_name"]=="aac" else ["-c:a","aac","-b:a","256k","-ar","48000"]
    cmd+=["-movflags","+faststart",str(tmp)]
    run(cmd)
    data=verify(tmp,x.ratio)
    need(n==data["逐帧时间戳核对"],"交付前后帧数不一致。")
    tmp.rename(dst)
    return data
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    c=sub.add_parser("check");c.add_argument("file",type=Path);c.add_argument("--ratio",choices=sv.SIZES)
    e=sub.add_parser("encode");g=e.add_mutually_exclusive_group(required=True)
    g.add_argument("--base");g.add_argument("--master",type=Path)
    e.add_argument("--first",type=int,default=0);e.add_argument("--overlay");e.add_argument("--overlay-first",type=int,default=0)
    e.add_argument("--audio",type=Path);e.add_argument("--out",required=True,type=Path)
    e.add_argument("--ratio",choices=sv.SIZES,required=True);e.add_argument("--clean",action="store_true",help="执行者已核对授权和原始干净画面")
    x=ap.parse_args()
    print(json.dumps(verify(x.file,x.ratio) if x.action=="check" else encode(x),ensure_ascii=False))
    print("仅复核技术参数。无水印、内容、授权、响度和口型仍须核对原件及成片。")
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,TypeError,KeyError) as e:sys.exit(str(e))

