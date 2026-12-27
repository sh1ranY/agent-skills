"""Build a private, editable HyperFrames scene from a small SDR shot list. Never rewrites inputs."""
import argparse
from html import escape
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile
sys.dont_write_bytecode=True
import os
from footage import local, metadata, ff, emit

def require(test, reason):
    if not test:
        raise ValueError(reason)

def number(value,low=None,high=None):
    require(type(value) in (int,float) and math.isfinite(value),f"无效数值 {value}")
    require((low is None or value>=low) and (high is None or value<=high),f"数值 {value} 超出范围 {low}–{high}")
    return value

def keys(d,allowed):
    require(isinstance(d,dict),"预期 JSON 对象")
    unknown=set(d)-set(allowed.split())
    require(not unknown,"未识别的参数 "+", ".join(sorted(unknown)))

def stamp(t):
    ms=round(t*1000)
    return "%02d:%02d:%02d,%03d"%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)

def make_text(plan,duration,w,h,fps,with_sound):
    nodes,anim,subs=[],[],[]
    def safe(s):
        require(isinstance(s,str) and s.strip() and "\n" not in s and "\r" not in s,"文字每项一行，不能留空")
        return escape(s.strip())
    for group in ["captions","cards"]:
        last=0
        for i,c in enumerate(plan.get(group,[]),1):
            tag=group+str(i)
            start=number(c["start"],0,duration)
            end=number(c["end"],0,duration+.0001)
            require(start>=last-.00001 and end-start>=1/fps,tag+" 时间重叠或过短")
            last=end
            dt=end-start
            attrs=f'id="{tag}" data-start="{start:.6f}" data-duration="{dt:.6f}"'
            if group=="captions":
                keys(c,"start end zh en accent anchor")
                zh=safe(c["zh"])
                en=safe(c["en"]) if c.get("en") else ""
                if c.get("accent"):
                    accent=safe(c["accent"])
                    require(accent in zh,tag+" 高亮词未出现在字幕里")
                    zh=zh.replace(accent,'<span class="hit">'+accent+'</span>',1)
                pos=c.get("anchor","bottom")
                require(pos in ["top","bottom","upper"],"anchor 只支持 top、upper 或 bottom")
                body=f'<span class="zh">{zh}</span>'
                if en: body+=f'<span class="en">{en}</span>'
                nodes.append(f'  <div {attrs} class="clip line {pos}" data-track-index="2" data-track-kind="captions">{body}</div>')
                subs.append(f'{i}\n{stamp(start)} --> {stamp(end)}\n'+c['zh'].strip()+("\n"+c["en"].strip() if en else ""))
            else:
                keys(c,"start end title detail side")
                pos=c.get("side","left")
                require(pos in ["left","right"],"side 只支持 left 或 right")
                body=f'<span class="key">{safe(c["title"])}</span>'
                if c.get("detail"): body+=f'<span class="sub">{safe(c["detail"])}</span>'
                nodes.append(f'  <div {attrs} class="clip note {pos}" data-track-index="1">{body}</div>')
                enter=min(.18,dt*.32)
                fade=min(.11,dt*.23)
                anim.append(f'edit.fromTo("#{tag}",{{y:{round(.016*min(w,h))},opacity:0}},{{y:0,opacity:1,duration:{enter:.5f},ease:"power3.out",immediateRender:false}},{start:.6f});')
                anim.append(f'edit.to("#{tag}",{{opacity:0,duration:{fade:.5f},ease:"power1.in"}},{end-fade:.6f});')
    audio=f'  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{duration:.7f}" data-track-index="3" data-volume="1"></audio>' if with_sound else ""
    portrait=w<h
    unit=min(w,h)
    design={"WIDTH":w,"HEIGHT":h,"SHAPE":"portrait" if portrait else "landscape","FPS":fps,
            "LEN":f"{duration:.7f}","ZH":round(unit*(.055 if portrait else .051)),
            "EN":round(unit*(.036 if portrait else .034)),"BIG":round(unit*(.084 if portrait else .081)),
            "SOUND":audio,"TEXT":"\n".join(nodes),"TIMELINE":"\n  ".join(anim)}
    template=(Path(__file__).resolve().parents[1]/"assets/composition.html").read_text(encoding="utf-8")
    return re.sub(r"@([A-Z]+)@",lambda m:str(design[m[1]]),template),"\n\n".join(subs)

def prepare(path,plan):
    keys(plan,"width height fps clips captions cards sound layers")
    w,h=plan.get("width",1920),plan.get("height",1080)
    fps=plan.get("fps",30)
    require(type(fps) is int and fps in (24,25,30,50,60),"这个简版只处理 24/25/30/50/60 整数帧")
    require(all(type(n) is int and 240<=n<=4096 and n%2==0 for n in (w,h)),"需要 240–4096 的偶数宽高")
    cache={}
    def load(s,kind):
        file=local(path.parent / Path(s["file"]).expanduser()) if not str(s["file"]).startswith("~") else local(s["file"])
        if file not in cache:
            cache[file]=metadata(file)
        m=cache[file]
        require(m[kind] is not None,f"{file.name} 无 {kind} 轨")
        start=number(s.get("in",0),0)
        d=float(m[kind].get("duration",m["duration"]))
        end=number(s["out"],start,d+.002)
        require(end-start>.005,"原片出点须晚于入点")
        return m,start,end
    clips=[]
    synced=[]
    frames=0
    for s in plan["clips"]:
        keys(s,"file in out focus focus_path gain")
        m,a,b=load(s,"video")
        v=m["video"]
        require(v.get("color_transfer") not in ("arib-std-b67","smpte2084","smpte428") and v.get("color_primaries") not in ("bt2020","smpte432") and "10" not in v.get("pix_fmt",""),"HDR、广色域或 10-bit 素材请先判断色彩管理方案")
        require(v.get("sample_aspect_ratio","1:1") in ("1:1","0:1","N/A"),"请先处理非方形像素")
        require(m["rotation"]%90==0,"请先校正任意角度旋转")
        n=round((b-a)*fps)
        require(n>=1,"镜头短于一帧")
        require("focus" not in s or "focus_path" not in s,"focus 与 focus_path 只能指定一种")
        x,y=s.get("focus",[.5,.5])
        points=s.get("focus_path",[[0,x,y]])
        require(isinstance(points,list) and 1<=len(points)<=24,"focus_path 需 1–24 个关键点")
        move=[]
        for sec,px,py in points:
            frame=round(number(sec,0,max(b-a,n/fps)+.00001)*fps)
            require((not move and frame==0) or (move and frame>move[-1][0]),"构图关键点须从 0 秒开始，按不同帧递增")
            move.append((frame,number(px,0,1),number(py,0,1)))
        clips.append((m,a,n,move))
        if m["audio"]:
            synced.append({"file":m["file"],"in":a,"out":min(b,float(m['audio'].get('duration',m['duration']))),
                           "at":frames/fps,"gain":s.get("gain",0),"fade":.006})
        frames+=n
    require(frames,"clips 至少有一个镜头")
    duration=frames/fps
    tracks=[]
    for s in plan.get("sound",synced)+plan.get("layers",[]):
        keys(s,"file in out at gain fade fade_in fade_out")
        m,a,b=load(s,"audio")
        at=number(s.get("at",0),0,duration)
        length=min(b-a,duration-at)
        require(length>.005 and (at+b-a<=duration+1/fps+.002),"音轨超出成片，请核对 at、in 和 out")
        fi=min(length/2,number(s.get("fade_in",s.get("fade",.008)),0))
        fo=min(length/2,number(s.get("fade_out",s.get("fade",.008)),0))
        tracks.append((m["file"],a,length,at,number(s.get("gain",0),-100,24),fi,fo))
    html,srt=make_text(plan,duration,w,h,fps,bool(tracks))
    return w,h,fps,frames,clips,tracks,html,srt

def center(move,axis):
    # Sum clamped linear segments. Times belong to the clip, not the main timeline.
    out=f"{move[0][axis]:.8f}"
    for p,q in zip(move,move[1:]):
        delta=q[axis]-p[axis]
        if delta:
            out+=f"+({delta:.8f})*clip((n-{p[0]})/{q[0]-p[0]},0,1)"
    return "("+out+")"

def picture(dest,w,h,fps,clips):
    with tempfile.TemporaryDirectory(prefix="diary-cut-") as tmp:
        folder=Path(tmp)
        parts=[]
        for i,(m,a,n,move) in enumerate(clips):
            path=folder/("%05d.mp4"%i)
            x,y=center(move,1),center(move,2)
            vf=(f"setpts=PTS-STARTPTS,fps={fps}:start_time=0,scale={w}:{h}:force_original_aspect_ratio=increase:"
                f"force_divisible_by=2:out_color_matrix=bt709:out_range=tv,"
                f"crop={w}:{h}:x='clip(iw*{x}-ow/2,0,iw-ow)':y='clip(ih*{y}-oh/2,0,ih-oh)',setsar=1,format=yuv420p")
            ff("-ss",a,"-i",m["file"],"-map","0:V:0","-an","-sn","-map_metadata",-1,
               "-vf",vf,"-frames:v",n,"-c:v","libx264","-preset","fast","-g",fps,"-keyint_min",fps,"-crf",14,"-threads",4,
               "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709","-video_track_timescale",fps*1000,"-movie_timescale",fps*1000,path)
            require(int(metadata(path)["video"].get("nb_frames",0))==n,f"第 {i+1} 段短帧，检查尾帧或素材帧率。不会补定格。")
            parts.append("file '"+path.name+"'\nduration %.9f"%(n/fps))
        listing=folder/"concat.txt"
        listing.write_text("\n".join(parts)+"\n",encoding="utf-8")
        ff("-f","concat","-safe",1,"-i",listing,"-map","0:V:0","-c","copy","-movie_timescale",fps*1000,"-movflags","+faststart",dest)

def mix(dest,tracks,duration):
    args=[]
    filters=[]
    for i,(src,a,length,at,gain,fi,fo) in enumerate(tracks):
        args+=["-ss",a,"-t",length,"-i",src]
        filters.append((f"[{i}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"asetpts=PTS-STARTPTS,atrim=duration={length:.7f},volume={gain}dB,"
            f"afade=t=in:d={fi:.6f},afade=t=out:st={length-fo:.7f}:d={fo:.6f},"
            f"adelay={round(at*48000)}S:all=1[a{i}]"))
    filters.append("".join(f"[a{i}]" for i in range(len(tracks)))+
        f"amix=inputs={len(tracks)}:normalize=0:duration=longest,apad,atrim=end_sample={round(duration*48000)}[mix]")
    ff(*args,"-filter_complex",";".join(filters),"-map","[mix]","-ar",48000,"-c:a","pcm_f32le",dest)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan")
    p.add_argument("project")
    a=p.parse_args()
    planpath=local(a.plan)
    folder=Path(a.project).expanduser().absolute()
    require(not folder.exists() and not folder.is_symlink(),"请选择未使用的工程目录，避免覆盖")
    plan=json.loads(planpath.read_text(encoding="utf-8-sig"))
    w,h,fps,n,clips,tracks,html,srt=prepare(planpath,plan)
    gsap=local(os.environ.get("GSAP_FILE", "node_modules/gsap/dist/gsap.min.js"))
    require(len(clips)<=100 and len(tracks)<=120,"长片按幕或段落分工程处理")
    folder.parent.mkdir(exist_ok=True,parents=True)
    estimated=w*h*n*.45+48000*8*n/fps
    require(shutil.disk_usage(folder.parent).free>estimated+300*1024*1024,"可用空间不足，请换盘或降低预览分辨率")
    folder.mkdir()
    assets=folder/"assets"
    assets.mkdir()
    shutil.copyfile(gsap,assets/"gsap.min.js")
    picture(assets/"picture.mp4",w,h,fps,clips)
    if tracks:
        mix(assets/"mix.wav",tracks,n/fps)
    if srt:
        (folder/"captions.srt").write_text(srt+"\n",encoding="utf-8")
    (folder/"index.html").write_text(html,encoding="utf-8")
    (folder/"hyperframes.json").write_text('{"paths":{"assets":"assets"},"media":{"autoProxy":false}}\n',encoding="utf-8")
    emit({"project":str(folder),"dimensions":[w,h],"frames":n,"fps":fps,"seconds":n/fps,
          "clips":len(clips),"audio_layers":len(tracks),"captions":len(plan.get("captions",[])),
          "notice":"工程已生成，仍须检查源声、裁切、时间线与最终文件。"})

if __name__=="__main__":
    try:
        main()
    except (RuntimeError,OSError,KeyError,ValueError,TypeError) as exc:
        sys.exit(f"无法生成工程：{exc}")
