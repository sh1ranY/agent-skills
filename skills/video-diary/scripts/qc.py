"""Technical screen of a delivered MP4. Metrics flag places to watch, not editorial approval."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys
sys.dont_write_bytecode = True
from footage import local, metadata, run, emit

NUM = r"-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
STAMP = re.compile(r"(\d{1,3}):([0-5]\d):([0-5]\d)[,.](\d{3})")

def read_srt(path, duration, bilingual=False):
    """Check cue structure only. No automatic corrections; offsets require the original audio."""
    content=local(path).read_text(encoding="utf-8-sig").strip()
    cues=[]
    issues=[]
    prev=0.0
    def seconds(m):
        h,mn,s,ms=map(int,m.groups())
        return h*3600+mn*60+s+ms/1000
    for i,block in enumerate(re.split(r"\n[ \t]*\n+",content),1):
        lines=block.strip().splitlines()
        if lines and lines[0].strip().isdigit():
            lines=lines[1:]
        stamps=lines[0].split("-->") if lines else []
        pair=[STAMP.fullmatch(t.strip()) for t in stamps]
        if len(pair)!=2 or not all(pair) or len(lines)<2:
            issues.append([i,"malformed_or_empty"])
            continue
        start,end=map(seconds,pair)
        text=[re.sub(r"<[^>]*>","",s).strip() for s in lines[1:]]
        if start < prev-.002:
            issues.append([i,"overlap_or_order"])
        if start>=end or end>duration+.04:
            issues.append([i,"time_out_of_range"])
        if end-start<.40:
            issues.append([i,"short"])
        if len(text)>2 or (bilingual and (len(text)!=2 or not re.search(r"[\u3400-\u9fff]",text[0]) or not re.search("[a-zA-Z]",text[-1]))):
            issues.append([i,"review_lines_or_language"])
        if any(len(re.findall(r"[\u3400-\u9fff]",s))>16 or len(s)>52 or re.match(r"[，。！？、；：,.!?]",s) for s in text):
            issues.append([i,"phone_readability"])
        prev=max(prev,end)
        cues.append((start,end))
    return {"cues":len(cues),"issues":issues}

def intervals(starts,ends,duration):
    return [[round(s,4),round(ends[i] if i<len(ends) else duration,4)] for i,s in enumerate(starts)]

def analyze(p,srt=None,bilingual=False,allow_silent=False):
    meta=metadata(p)
    v,a=meta["video"],meta["audio"]
    if not v:
        raise ValueError("找不到正片视频轨")
    fps=float(Fraction(v.get("avg_frame_rate") if v.get("avg_frame_rate") not in (None,"0/0") else v["r_frame_rate"]))
    total=float(v.get("duration",meta["duration"]))
    if not fps or not total:
        raise ValueError("无法确定实际帧率或时长")
    warnings=[]
    issues=[]
    if not a and not allow_silent:
        issues.append("missing_audio")
    if meta["tracks"]["video"]>1 or meta["tracks"]["audio"]>1:
        warnings.append("first_video_and_first_audio_only")
    cmd=["ffmpeg","-hide_banner","-nostats","-xerror","-nostdin","-loglevel","info",
         "-i",meta["file"],"-map","0:V:0","-vf",
         "scale=384:-2,format=yuv420p,showinfo=checksum=1,blackdetect=d=0:pix_th=.075:pic_th=.98,"
         "freezedetect=n=-51dB:d=0.45,scdet=threshold=7","-fps_mode","passthrough"]
    if a:
        cmd+=["-map","0:a:0","-af","silencedetect=n=-48dB:d=0.65,ebur128=peak=true:framelog=info"]
    cmd+=["-f","null","-"]
    frames=0
    last=None
    pts_issues=[]
    cuts=[]
    black=[]
    luma=[]
    single_frame=[]
    f_start,f_end,s_start,s_end=[],[],[],[]
    lufs,peak,lra=None,None,None
    measures={}
    errors=[]
    frame_re=re.compile(r"n:\s*(\d+)\s+pts:.*?pts_time:\s*("+NUM+")")
    ev_re=re.compile(r"(freeze_start|freeze_end|silence_start|silence_end|lavfi.scd.time):\s*("+NUM+")")
    events={"freeze_start":f_start,"freeze_end":f_end,"silence_start":s_start,"silence_end":s_end,"lavfi.scd.time":cuts}
    level_re=re.compile(r"t:\s*("+NUM+r").*?\sM:\s*("+NUM+r")\s+S:\s*("+NUM+r")")
    with subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,errors="replace") as proc:
        for line in proc.stderr:
            if "Parsed_showinfo" in line:
                m=frame_re.search(line)
                if m:
                    pts=float(m[2])
                    if last is not None and abs((pts-last)*fps-1)>.35:
                        pts_issues.append(round(pts,4))
                    brightness=re.search(r"mean:\[\s*(\d+)",line)
                    if brightness:
                        luma.append((pts,int(brightness[1])))
                        if len(luma)==3:
                            (_,left),(when,middle),(_,right)=luma
                            if (min(abs(middle-left),abs(middle-right))>55 and abs(left-right)<24
                                    and (middle-left)*(middle-right)>0):
                                single_frame.append(round(when,5))
                            luma.pop(0)
                    frames+=1
                    last=pts
                continue
            if "Parsed_ebur128" in line:
                m=level_re.search(line)
                if m and float(m[2])>-70:
                    t=float(m[1])
                    bucket=int(max(t-.0001,0)//5)*5
                    measures.setdefault(bucket,[]).append(float(m[2]))
                continue
            if "black_start:" in line:
                m=re.search(r"black_start:("+NUM+r")\s+black_end:("+NUM+r")",line)
                if m:
                    black.append([float(m[1]),float(m[2])])
            for k,x in ev_re.findall(line):
                events[k].append(float(x))
            if a:
                line=line.strip()
                if re.match(r"(I|Peak|LRA):\s*",line):
                    tag,val=line.split()[:2]
                    val=float(val) if re.fullmatch(NUM,val) else None
                    if tag=="I:": lufs=val
                    if tag=="LRA:": lra=val
                    if tag=="Peak:": peak=val
            if line.strip():
                errors.append(line.strip()[:240])
                errors=errors[-7:]
        if proc.wait():
            raise RuntimeError("解码失败\n"+"\n".join(errors))
    if not frames:
        raise RuntimeError("无法读取帧日志，请核对 FFmpeg 版本")
    if v.get("nb_frames","").isdigit() and int(v["nb_frames"])!=frames:
        issues.append("decoded_frame_count_mismatch")
    if pts_issues:
        warnings.append("irregular_frame_intervals_check_vfr")
    if abs(frames-total*fps)>1.01:
        warnings.append("duration_frame_count_mismatch")
    freezes=intervals(f_start,f_end,total)
    # FFmpeg closes an all-black tail on the last frame timestamp.
    if black and abs(black[-1][1]-last)<.02/fps and luma and luma[-1][1]<36:
        black[-1][1]=total
    flashes=[[round(x,4),round(y,4)] for x,y in zip(cuts,cuts[1:]) if 0<(y-x)*fps<=2.2]
    if black: warnings.append("black_candidates")
    if freezes: warnings.append("still_candidates")
    if flashes: warnings.append("fast_cut_pairs")
    if single_frame: warnings.append("single_frame_luma_spike")
    if not luma: warnings.append("luma_flash_test_unavailable")
    result={"file":str(Path(p).resolve()), "ffmpeg":run(["ffmpeg","-version"]).decode().splitlines()[0].split()[2],
            "display":meta["display"],"rotation":meta["rotation"],"tracks":meta["tracks"],
            "video":{"duration":total,"fps":round(fps,5),"decoded_frames":frames,"codec":v.get("codec_name"),
                     "primaries":v.get("color_primaries"),"transfer":v.get("color_transfer"),"matrix":v.get("color_space"),
                     "pts_irregular_count":len(pts_issues),"first_pts_flags_s":pts_issues[:15],
                     "black_s":black,"still_s":freezes,"rapid_cut_pairs_s":flashes,"luma_flash_s":single_frame},
            "audio":None,"blocking":issues,"review":warnings}
    if a:
        start_gap=round((float(a.get("start_time",0))-float(v.get("start_time",0)))*1000,2)
        end_gap=round(start_gap+(float(a["duration"])-total)*1000,2) if "duration" in a else None
        if end_gap is None:
            warnings.append("end_gap_not_available")
        if max(abs(start_gap),abs(end_gap or 0))>max(50,1000/fps+2):
            warnings.append("av_boundary_mismatch")
        if peak is None or lufs is None or lufs<=-69:
            if not allow_silent: issues.append("silent_or_unmeasured")
        elif peak>-1.0:
            warnings.append("true_peak_above_minus_1")
        if peak is not None and peak>=0:
            issues.append("true_peak_at_or_above_0")
        if s_start: warnings.append("silence_candidates")
        result["audio"]={"codec":a.get("codec_name"),"rate":a.get("sample_rate"),"channels":a.get("channels"),
             "audio_minus_video_ms":[start_gap,end_gap],"lufs_i":lufs,"true_peak_dbtp":peak,"lra_lu":lra,
             "silence_s":intervals(s_start,s_end,total),
             "lufs_m_5s_bins_start_min_max":[[s,min(vals),max(vals)] for s,vals in sorted(measures.items())]}
    if srt:
        subs=read_srt(srt,total,bilingual)
        result["srt"]=subs
        if subs["issues"]: warnings.append("srt_candidates")
        if any(ii[1] in {"time_out_of_range","overlap_or_order","malformed_or_empty"} for ii in subs["issues"]):
            issues.append("srt_invalid")
    if bilingual and not srt:
        issues.append("bilingual_check_needs_srt")
    result["scope"]="首条主画面与第一音轨。黑场、静帧、相邻硬切、单帧亮度突变为候选，轨道时间差不能证明口型同步。未判断剧情、字幕语义、隐私、手机试听。"
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--srt")
    parser.add_argument("--bilingual",action="store_true")
    parser.add_argument("--allow-silent",action="store_true")
    args=parser.parse_args()
    try:
        data=analyze(args.file,args.srt,args.bilingual,args.allow_silent)
        emit(data)
        sys.exit(2 if data["blocking"] else 0)
    except (RuntimeError,OSError,ValueError,ZeroDivisionError) as e:
        sys.exit(str(e))
