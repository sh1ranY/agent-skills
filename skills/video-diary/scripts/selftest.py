"""Offline regression tests. Temporary artificial media only. --render also exercises HyperFrames."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
sys.dont_write_bytecode=True
from footage import ff, run, emit, metadata
from project import prepare
from qc import analyze

def ensure(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def main(work,render):
    os.environ.update(DO_NOT_TRACK="1",HYPERFRAMES_NO_TELEMETRY="1")
    bad=work/"fault.mp4"
    subs=work/"fault.srt"
    # A one-frame blackout, a one-frame white flash, a frozen middle and an empty sound track.
    ff("-f","lavfi","-i","testsrc2=size=640x360:rate=30:duration=3",
       "-f","lavfi","-i","anullsrc=r=48000:cl=stereo:d=3",
       "-vf",("drawbox=color=black:t=fill:enable='eq(n,9)',drawbox=color=white:t=fill:enable='eq(n,20)',"
              "drawbox=color=blue:t=fill:enable='between(n,30,53)'"),
       "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",bad)
    subs.write_text("1\n00:00:00,000 --> 00:00:01,100\n甲\nFirst\n\n2\n00:00:00,900 --> 00:00:04,100\n乙\nLast\n",encoding="utf-8")
    fail=analyze(bad,subs,True)
    v=fail["video"]
    ensure(v["decoded_frames"]==90 and any(abs(t-.3)<.01 for t,end in v["black_s"]),"未检出单帧黑场")
    ensure(any(abs(t-20/30)<.01 for t in v["luma_flash_s"]),"未检出白闪")
    ensure(any(abs(a-1)<.04 and abs(b-1.8)<.04 for a,b in v["still_s"]),"未检出冻结")
    ensure("silent_or_unmeasured" in fail["blocking"] and fail["audio"]["silence_s"],"未检出静音")
    ensure("srt_invalid" in fail["blocking"] and {"time_out_of_range","overlap_or_order"}<=set(x[1] for x in fail["srt"]["issues"]),"未检出字幕错误")
    good=work/"素材 one.mp4"
    ff("-f","lavfi","-i","testsrc2=size=640x360:rate=30:duration=3",
       "-f","lavfi","-i","sine=frequency=500:sample_rate=48000:duration=3",
       "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",good)
    baseline=analyze(good)
    ensure(not baseline["blocking"] and not baseline["video"]["still_s"] and not baseline["video"]["black_s"]
           and not baseline["video"]["luma_flash_s"],"正常样片被误报")
    planpath=work/"plan.json"
    plan={"width":640,"height":360,"fps":30,
        "clips":[{"file":good.name,"in":.2,"out":1.3},{"file":good.name,"in":1.5,"out":2.4,"gain":-3}],
        "layers":[{"file":good.name,"in":0,"out":.4,"at":1,"gain":-23,"fade_out":.06}],
        "captions":[{"start":.2,"end":1.8,"zh":"试片","en":"Test clip"}]}
    invalid=[
        dict(plan,clips=[{"file":good.name,"out":3.5}]),
        dict(plan,clips=[{"file":good.name,"out":1,"focus_path":[[0,.5,.5],[0,.4,.5]]}]),
        dict(plan,captions=plan["captions"]*2),
        dict(plan,sound=[{"file":good.name,"out":1,"at":1.9}])]
    for item in invalid:
        try:
            prepare(planpath,item)
        except ValueError:
            continue
        raise RuntimeError("越界或重叠的工程未被拒绝")
    planpath.write_text(json.dumps(plan,ensure_ascii=False),encoding="utf-8")
    scene=work/"scene"
    cmd=[sys.executable,"-B",str(Path(__file__).with_name("project.py")),str(planpath),str(scene)]
    project=json.loads(run(cmd))
    ensure(project["frames"]==60 and project["audio_layers"]==3,"两段同期声或外加轨丢失")
    pic=metadata(scene/"assets/picture.mp4")
    mix=metadata(scene/"assets/mix.wav")
    ensure(abs(pic["duration"]-2)<.001 and abs(mix["duration"]-2)<.001,"拼接后时长有误")
    before=(scene/"index.html").read_bytes()
    existing=subprocess.run(cmd,capture_output=True)
    ensure(existing.returncode!=0 and "避免覆盖" in existing.stderr.decode(errors="replace") and
           (scene/"index.html").read_bytes()==before,"现有工程保护失败")
    result={"detected":["black","white_flash","freeze","silence","srt_overlap","srt_overrun"],
            "control":"pass","invalid_plans_rejected":len(invalid),"overwrite_protection":"pass",
            "sync_plus_layer":{"frames":project["frames"],"seconds":mix["duration"]},"render":"not requested"}
    if render:
        file=work/"render.mp4"
        check=json.loads(run(["hyperframes","check",scene,"--at-transitions","--json"]))
        ensure(check["ok"] and not check.get("browserSkipped",True),"HyperFrames 未通过浏览器检查")
        run(["hyperframes","render",scene,"--quality","draft","--workers","1","--no-browser-gpu","--strict","--output",file])
        data=analyze(file,scene/"captions.srt",True)
        ensure(not data["blocking"] and data["video"]["decoded_frames"]==60 and data["srt"]["cues"]==1 and
               not data["video"]["black_s"] and not data["video"]["still_s"] and data["audio"]["true_peak_dbtp"] is not None and
               max(abs(x) for x in data["audio"]["audio_minus_video_ms"])<40,"输出帧数、声音或字幕检查失败")
        result["render"]={"frames":data["video"]["decoded_frames"],"audio_seconds":mix["duration"],
            "lufs_i":data["audio"]["lufs_i"],"review":data["review"]}
    emit(result)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--render",action="store_true")
    args=p.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="diary-fixture-") as work:
            main(Path(work),args.render)
    except (RuntimeError,ValueError,OSError) as exc:
        sys.exit(str(exc))
