# Local tools

Run commands from the `video-diary` folder. Use Python 3.12 with FFmpeg and FFprobe on PATH. The contact sheet needs a build with `drawtext`. The scene builder needs H.264, AAC and a local copy of GSAP. Set `GSAP_FILE` to an existing `gsap.min.js` or install `gsap@3.15.0` in a scratch project and point `GSAP_FILE` there. No vendor bundle is included.

```sh
python3 -B scripts/footage.py scan ./clips
python3 -B scripts/footage.py sheet ./clips/scene.mp4 --count 8 --cols 4 -o ./sheet.png
python3 -B scripts/qc.py ./final.mp4 --srt ./captions.srt --bilingual
python3 -B scripts/selftest.py
```

The inventory includes local paths. A folder scan descends into non-hidden media folders. Use an explicit file for narrow scope. The optional `asr` subcommand needs Apple silicon, NumPy, mlx-whisper and an explicit local model directory via `--model`. Check the draft by ear.

For an editable SDR scene, place a plan next to the named source clip. Review every path, including audio layers, before running it. Use media you control and a new output directory.

```json
{
  "width": 640, "height": 360, "fps": 30,
  "clips": [{"file": "scene.mp4", "in": 0.2, "out": 2.2}],
  "captions": [{"start": 0.2, "end": 1.8, "zh": "出发", "en": "Off we go"}]
}
```

```sh
python3 -B scripts/project.py ./plan.json ./new-scene
python3 -B scripts/selftest.py --render
```

The second command additionally requires a local HyperFrames CLI and its supported browser. It creates temporary synthetic fixtures and a two-second draft with a test tone. Keep exports outside version control. Respect the terms of any separately installed tools and assets.

工具仅处理显式选择的本地文件。音频层和字幕路径也属于素材范围。技术检查无法判断人物授权、叙事准确性和审美质量。
