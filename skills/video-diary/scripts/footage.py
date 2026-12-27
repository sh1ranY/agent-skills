"""Read-only local source inventory, time-coded selection sheets and MLX rough transcripts."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

MEDIA = {".mov", ".mp4", ".m4v", ".webm", ".mkv", ".mts", ".avi", ".mxf", ".wav", ".m4a", ".aac", ".mp3", ".flac"}

def run(args, **kwargs):
    result = subprocess.run([str(s) for s in args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace")[-1800:] or "媒体命令失败")
    return result.stdout

def ff(*args, **kwargs):
    return run(["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-n",*args],**kwargs)

def local(name):
    p = Path(name).expanduser().resolve(strict=True)
    if not p.is_file():
        raise ValueError("不是本地媒体文件 %s" % p)
    return p

def metadata(name):
    path = local(name)
    d = json.loads(run(["ffprobe","-v","error","-show_entries",
        "stream=index,codec_type,codec_name,width,height,sample_aspect_ratio,r_frame_rate,avg_frame_rate,pix_fmt,start_time,duration,nb_frames,color_space,color_transfer,color_primaries,channels,sample_rate:stream_disposition=attached_pic:stream_side_data=rotation:format=duration,size:format_tags=creation_time",
        "-of","json",path]))
    v = [s for s in d["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic",0)]
    a = [s for s in d["streams"] if s["codec_type"]=="audio"]
    if not (v or a):
        raise ValueError("没有可用的音视频流")
    fmt = d["format"]
    detail = {"file":str(path), "bytes":int(fmt["size"]), "duration":float(fmt.get("duration",0)),
              "recorded_tag":fmt.get("tags",{}).get("creation_time"),
              "video":v[0] if v else None, "audio":a[0] if a else None,
              "tracks":{"video":len(v),"audio":len(a),"covers":sum(s.get("disposition",{}).get("attached_pic",0) for s in d["streams"])}}
    if v:
        rot = next((int(s["rotation"]) for s in v[0].get("side_data_list",[]) if "rotation" in s),0)
        wh = [v[0]["width"],v[0]["height"]]
        detail.update(display=wh[::-1] if rot%180 else wh, rotation=rot)
    return detail

def emit(data):
    print(json.dumps(data,ensure_ascii=False,allow_nan=False))

def scan(a):
    seen,failed=set(),0
    for f in a.paths:
        base=Path(f).expanduser()
        candidates=sorted((p for p in base.rglob("*") if p.suffix.lower() in MEDIA and p.is_file()
            and not p.is_symlink() and not any(k.startswith(".") for k in p.relative_to(base).parts))) if base.is_dir() else [base]
        for p in candidates:
            if p.resolve() in seen:
                continue
            seen.add(p.resolve())
            try:
                emit(metadata(p))
            except (ValueError, RuntimeError, OSError) as err:
                emit({"file":str(p),"error":str(err)})
                failed+=1
    if not seen:
        raise ValueError("没有读到支持的媒体，请先检查日期、挂载和授权。")
    return 1 if failed else 0

def window(a):
    d=metadata(a.file)
    end=a.end if a.end is not None else d["duration"]
    if not 0<=a.start<end<=d["duration"]+.002:
        raise ValueError("检查起止时间，原片长 %.3f 秒" % d["duration"])
    return d,a.start,end

def sheet(a):
    d,start,end=window(a)
    if not d["video"] or not 1<=a.count<=48 or not 1<=a.cols<=8:
        raise ValueError("需要视频、1–48 个样本、1–8 列")
    out=Path(a.out).expanduser().absolute()
    if out.suffix.lower() not in (".jpg",".png") or out.exists() or out.is_symlink():
        raise ValueError("请指定一个未使用的 .jpg / .png 文件名")
    w,h=(320,180) if d["display"][0]>=d["display"][1] else (180,320)
    cols=min(a.count,a.cols)
    frames=[]
    times=[]
    for i in range(a.count):
        t=round(start+(end-start)*(i+.5)/a.count,5)
        stamp="%02d\\:%02d.%03d"%(int(t//60),int(t%60),int(t*1000)%1000)
        vf=(f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
            f"drawtext=font=Menlo:text='{stamp}':fontsize=14:fontcolor=white:box=1:boxcolor=black@0.72:x=6:y=6")
        raw=ff("-ss",t,"-i",d["file"],"-map","0:V:0","-frames:v",1,"-vf",vf,"-pix_fmt","rgb24","-f","rawvideo","pipe:1")
        if len(raw)!=w*h*3:
            raise ValueError("未取到 %.3fs 的帧，请前移出点或减少抽样数" % t)
        frames.append(raw)
        times.append(t)
    ff("-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-i","pipe:0","-vf",
       f"tile={cols}x{math.ceil(a.count/cols)}:padding=3:color=black","-frames:v",1,"-q:v",2,"-update",1,out,input=b"".join(frames))
    if not out.is_file() or not out.stat().st_size:
        raise ValueError("取样图未生成")
    emit({"sheet":str(out),"requested_source_seconds":times})

def asr(a):
    d,start,end=window(a)
    if not d["audio"]:
        raise ValueError("没有音轨")
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    model=Path(a.model).expanduser().resolve(strict=True)
    if not model or not (model/"config.json").is_file():
        raise ValueError("找不到离线 MLX Whisper 模型。用 --model 指定已有模型目录。")
    try:
        import numpy as np
        import mlx_whisper
    except ImportError as exc:
        raise RuntimeError("Optional ASR requires NumPy, mlx-whisper and an existing local model.") from exc
    if end-start>1800:
        raise ValueError("长素材按候选时段分段，单次上限 30 分钟，原片时间不重置")
    arr=np.frombuffer(ff("-ss",start,"-t",end-start,"-i",d["file"],"-map","0:a:0","-vn","-ac",1,"-ar",16000,"-f","f32le","-"),dtype=np.float32).copy()
    if not len(arr):
        raise ValueError("该段无可用声音")
    rows=[]
    if np.max(np.abs(arr))>1e-5:
        res=mlx_whisper.transcribe(arr,path_or_hf_repo=str(model),task="transcribe",language=a.language,
            initial_prompt=a.context or None,condition_on_previous_text=False,verbose=None,temperature=0.0,word_timestamps=True)
        def t(x):
            return round(float(x)+start,3)
        for s in res["segments"]:
            rows.append({"in":t(s["start"]),"out":t(s["end"]),"draft":s["text"],
                "words":[[t(w["start"]),t(w["end"]),w["word"],round(float(w.get("probability",0)),3)] for w in s.get("words",[])]})
    emit({"file":d["file"],"model":model.name,"window":[start,end],"clock":"source seconds",
          "status":"未校对。回听人名、金额、语义、叠话和静音。","segments":rows})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    s=sub.add_parser("scan",help="输出 JSONL，一条素材一行")
    s.add_argument("paths",nargs="+")
    for key in ["sheet","asr"]:
        q=sub.add_parser(key)
        q.add_argument("file")
        q.add_argument("--start",type=float,default=0)
        q.add_argument("--end",type=float)
        if key=="sheet":
            q.add_argument("--count",type=int,default=12)
            q.add_argument("--cols",type=int,default=4)
            q.add_argument("-o","--out",required=True)
        else:
            q.add_argument("--model",required=True)
            q.add_argument("--context",default="")
            q.add_argument("--language",default="zh")
    a=p.parse_args()
    if a.mode=="asr":
        return asr(a)
    return scan(a) if a.mode=="scan" else sheet(a)

if __name__=="__main__":
    try:
        sys.exit(main())
    except (RuntimeError,OSError,ValueError) as exc:
        sys.exit(str(exc))
