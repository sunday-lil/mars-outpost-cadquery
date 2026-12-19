# -*- coding: utf-8 -*-
"""五幕演示片总装：3D 帧→片段（带字幕条）→各幕拼接→配音/配乐/字幕烧录→2-pass 压制。
用法: python tools/assemble_film.py [--until clips|acts|final]
"""
import os, subprocess, sys, time, math, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = "D:/ffmpeg/bin/ffmpeg.exe"
EX = "exports"
F2 = os.path.join(EX, "film2")
CL = os.path.join(F2, "clips"); os.makedirs(CL, exist_ok=True)
TMP = os.path.join(EX, "_asm"); os.makedirs(TMP, exist_ok=True)
CARDS = os.path.join(EX, "cards")
VO = os.path.join(EX, "audio", "vo")
SUBS = os.path.join(EX, "subtitles", "final.srt")
FONT = "C\\:/Windows/Fonts/msyh.ttc"; FONTB = "C\\:/Windows/Fonts/msyhbd.ttc"
W, H, FPS = 1920, 1080, 24
ACT_DUR = [30, 60, 56, 75, 30]
VO_DELAY = [3.2, 4.0, 3.3, 3.2, 3.3]
ACT_START = [0, 30, 90, 146, 221]

def run(cmd, quiet=True, **kw):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kw)
    if r.returncode != 0:
        print("CMD FAIL:", " ".join(cmd)[:300]); print(r.stdout.decode("utf-8", "ignore")[-1500:]); raise SystemExit(1)
    return r.stdout.decode("utf-8", "ignore")

ENC = ["-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(FPS)]

def caption_filter(text):
    """顶部左侧字幕条：琥珀竖条 + 半透明底 + 白字"""
    t = text.replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")
    return (f"drawbox=x=64:y=54:w=10:h=64:color=0xC67C44:t=fill,"
            f"drawbox=x=74:y=54:w=iw-74:h=64:color=black@0.42:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{t}':fontcolor=0xF4EFE6:fontsize=40:x=108:y=66:shadowcolor=black@0.6:shadowx=2:shadowy=2")

# ───────────── 1. 镜头帧 → 片段 ─────────────
SHOTS = [  # name, frames_used, caption
    ("orbit360", 600, "360° 环绕 · 全站 32 个零件 · 235 万三角面"),
    ("yoke", 336, "创新① 塔托轭环 · 轭环压滚轮 —— 塔只承重，不卡死转环"),
    ("ghpush", 432, "创新② 2V 测地线温室 · 80 个三角面 · 杆长差不到百分之三"),
    ("rocket", 240, "发射区 · 离子推进动力段 · 返回火箭"),
    ("ringlab", 336, "核心 · 居住环 Ø65 m 悬高 55 m ｜ 实验舱 · 加压廊道"),
    ("dive", 192, "俯冲 · 全站空间关系：环心居中，六区放射"),
    ("ghinside", 192, "温室内 · 664 株叶菜 · 三层水培架 · 滴灌管"),
    ("isru", 216, "ISRU 制氧站 · 六轮火星车 · 机械臂采样 · 低温管路"),
    ("weather", 192, "气象站 · 温湿压百叶箱 ｜ 光伏翼阵 · 自动对日"),
    ("tunnel", 168, "轮毂与加压廊道 · 1.8 m 人物比例尺"),
    ("rocket2", 120, "发射区 · 返回火箭与四条着陆腿"),
    ("pano", 192, "全站收束 · 32 个零件 · 6 大功能区"),
]

def make_clips(only=None):
    for name, n, cap in SHOTS:
        if only and name not in only: continue
        out = os.path.join(CL, name + ".mp4")
        if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(os.path.join(F2, name)):
            continue
        t0 = time.time()
        run([FF, "-y", "-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(F2, name, "f_%04d.png"),
             "-frames:v", str(n), "-vf", caption_filter(cap) + ",format=yuv420p"] + ENC + [out])
        print(f"[clip] {name} {n}f {time.time()-t0:.0f}s", flush=True)

# ───────────── 2. 静帧 → 片段 ─────────────
def still(src, dur, out, fade=0.0, zoom=None):
    vf = []
    if zoom:
        z0, z1 = zoom; frames = int(dur * FPS)
        vf.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},zoompan=z='{z0}+({z1}-{z0})*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
    else:
        vf.append(f"scale={W}:{H}")
    if fade > 0:
        vf.append(f"fade=t=in:st=0:d={fade}")
        vf.append(f"fade=t=out:st={dur - fade:.2f}:d={fade}")
    vf.append("format=yuv420p")
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", src, "-vf", ",".join(vf)] + ENC + [out])

def build_still_clips():
    still(os.path.join(CARDS, "act1_title.png"), 5.0, os.path.join(TMP, "act1_title.mp4"), fade=0.6)
    for n, sec in ((2, 4.0), (3, 3.0), (4, 3.0), (5, 3.0)):
        still(os.path.join(CARDS, f"act{n}_ch.png"), sec, os.path.join(TMP, f"act{n}_ch.mp4"), fade=0.45)
    still(os.path.join(CARDS, "act4_arch.png"), 10.0, os.path.join(TMP, "a4_arch.mp4"), zoom=(1.0, 1.045))
    still(os.path.join(CARDS, "act4_cli.png"), 6.0, os.path.join(TMP, "a4_cli.mp4"), zoom=(1.03, 1.0))
    still(os.path.join(TMP, "a4_summary.mp4") if False else os.path.join(CARDS, "act4_summary.png"), 2.0, os.path.join(TMP, "a4_summary.mp4"), fade=0.4)
    still(os.path.join(CARDS, "act5_usage.png"), 12.0, os.path.join(TMP, "a5_usage.mp4"), zoom=(1.0, 1.035))
    still(os.path.join(CARDS, "act5_outputs.png"), 6.0, os.path.join(TMP, "a5_outputs.mp4"), zoom=(1.03, 1.0))
    still(os.path.join(CARDS, "act5_end.png"), 9.0, os.path.join(TMP, "a5_end.mp4"), fade=0.8)

# ───────────── 3. 分屏（代码卡 + 画中画 3D）─────────────
def build_split():
    # 4-A: Hoop → PiP yoke（12 s）
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-t", "12", "-i", os.path.join(CARDS, "act4_code1.png"),
         "-i", os.path.join(CL, "yoke.mp4"),
         "-filter_complex",
         "[1:v]trim=end_frame=288,setpts=PTS-STARTPTS,scale=560:315,pad=564:319:2:2:color=0xC67C44[p];"
         "[0:v][p]overlay=1348:520:enable='between(t,0,12)',format=yuv420p[v]",
         "-map", "[v]", "-t", "12"] + ENC + [os.path.join(TMP, "a4_code1.mp4")])
    # 4-B: strut → PiP rocket（12 s，rocket 240 帧循环补足）
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-t", "12", "-i", os.path.join(CARDS, "act4_code2.png"),
         "-stream_loop", "2", "-i", os.path.join(CL, "rocket.mp4"),
         "-filter_complex",
         "[1:v]trim=end_frame=288,setpts=PTS-STARTPTS,scale=560:315,pad=564:319:2:2:color=0xE0A050[p];"
         "[0:v][p]overlay=1348:520:enable='between(t,0,12)',format=yuv420p[v]",
         "-map", "[v]", "-t", "12"] + ENC + [os.path.join(TMP, "a4_code2.mp4")])

# ───────────── 4. 参数形变 7 档交叉溶解（30 s）─────────────
def build_morph():
    d = (30.0 + 6 * 0.8) / 7.0        # 每档 4.971 s
    fx = 0.8
    ins = []
    for i in range(1, 8):
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.4f}", "-i", os.path.join(CARDS, f"act4_morph_{i:02d}.png")]
    fc = ""
    for k in range(7):
        fc += f"[{k}:v]fps=24,format=yuv420p,settb=AVTB[v{k}];"
    prev = "[v0]"
    for k in range(1, 7):
        off = f"{k * (d - fx):.3f}"
        nxt = f"[x{k}]"
        fc += f"{prev}[v{k}]xfade=transition=fade:duration={fx}:offset={off}{nxt};"
        prev = nxt
    fc = fc.rstrip(";") + f";{prev}format=yuv420p[vout]"
    run([FF, "-y"] + ins + ["-filter_complex", fc, "-map", "[vout]", "-t", "30"] + ENC + [os.path.join(TMP, "a4_morph.mp4")])

# ───────────── 5. 各幕拼接 ─────────────
def concat(files, out):
    lst = out + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for x in files: f.write(f"file '{os.path.abspath(x).replace(os.sep, '/')}'\n")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])

def build_acts():
    C = lambda n: os.path.join(CL, n + ".mp4")
    T = lambda n: os.path.join(TMP, n + ".mp4")
    acts = [
        [T("act1_title"), C("orbit360")],
        [T("act2_ch"), C("yoke"), C("ghpush"), C("rocket"), C("ringlab")],
        [T("act3_ch"), C("dive"), C("ghinside"), C("isru"), C("weather"), C("tunnel"), C("rocket2"), C("pano")],
        [T("act4_ch"), T("a4_code1"), T("a4_code2"), T("a4_arch"), T("a4_cli"), T("a4_morph"), T("a4_summary")],
        [T("act5_ch"), T("a5_usage"), T("a5_outputs"), T("a5_end")],
    ]
    for i, files in enumerate(acts, 1):
        out = os.path.join(TMP, f"act{i}.mp4")
        concat(files, out)
        # 时长核对与补齐/裁切
        info = subprocess.run([FF, "-hide_banner", "-i", out], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode("utf-8", "ignore")
        hh, mm, ss = info.split("Duration: ")[1].split(",")[0].strip().split(":")
        cur = int(hh) * 3600 + int(mm) * 60 + float(ss)
        target = ACT_DUR[i - 1]
        if abs(cur - target) > 0.08:
            fixed = os.path.join(TMP, f"act{i}_fit.mp4")
            if cur < target:
                run([FF, "-y", "-i", out, "-vf", f"tpad=stop_mode=clone:stop_duration={target - cur + 0.2:.2f},trim=duration={target},setpts=PTS-STARTPTS,format=yuv420p", "-an"] + ENC + [fixed])
            else:
                run([FF, "-y", "-i", out, "-vf", f"trim=duration={target},setpts=PTS-STARTPTS", "-an"] + ["-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(FPS), fixed])
            os.replace(fixed, out); cur = target
        print(f"[act{i}] {cur:.2f}s (目标 {target})", flush=True)

# ───────────── 6. 配乐 + 混音 + 字幕烧录 + 成片 ─────────────
def build_bgm():
    out = os.path.join(EX, "audio", "bgm.wav")
    run([FF, "-y", "-f", "lavfi", "-i", "sine=frequency=55:duration=251",
         "-f", "lavfi", "-i", "sine=frequency=82.41:duration=251",
         "-f", "lavfi", "-i", "sine=frequency=110:duration=251",
         "-f", "lavfi", "-i", "sine=frequency=164.81:duration=251",
         "-f", "lavfi", "-i", "anoisesrc=d=251:c=brown:a=0.4:r=44100",
         "-filter_complex",
         "[0]volume=0.50[a];[1]volume=0.30[b];[2]volume=0.22[c];[3]volume=0.10[e];[4]lowpass=f=220,volume=0.10[d];"
         "[a][b][c][e][d]amix=inputs=5:normalize=0,tremolo=f=0.11:d=0.30,lowpass=f=1200,afade=t=in:st=0:d=4,afade=t=out:st=241:d=10,volume=0.16[out]",
         "-map", "[out]", "-ar", "44100", "-ac", "2", out])
    return out

def build_final():
    acts = [os.path.join(TMP, f"act{i}.mp4") for i in range(1, 6)]
    listed = os.path.join(TMP, "acts.txt")
    with open(listed, "w", encoding="utf-8") as f:
        for a in acts: f.write(f"file '{os.path.abspath(a).replace(os.sep, '/')}'\n")
    pics = os.path.join(TMP, "picture.mp4")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", listed, "-c", "copy", pics])
    bgm = build_bgm()
    # 音频混音：五段旁白按幕起点+延迟 adelay，与 BGM 混合后响度归一
    ins = []; fc = ""
    for i in range(1, 6):
        ins += ["-i", os.path.join(VO, f"act{i}.mp3")]
        ms = int(round((ACT_START[i - 1] + VO_DELAY[i - 1]) * 1000))
        fc += f"[{i-1}:a]aresample=44100,volume=1.9,adelay={ms}|{ms}[a{i}];"
    ins += ["-i", bgm]
    fc += "".join(f"[a{i}]" for i in range(1, 6)) + "[5:a]amix=inputs=6:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[amix]"
    mixwav = os.path.join(EX, "audio", "mix.wav")
    run([FF, "-y"] + ins + ["-filter_complex", fc, "-map", "[amix]", "-t", "251", "-ar", "48000", mixwav])
    # 字幕烧录 + 音频封装（一次编码，crf 中间母版）
    master = os.path.join(TMP, "master.mp4")
    style = "FontName=Microsoft YaHei,FontSize=13,PrimaryColour=&H00F4EFE6,OutlineColour=&H64000000,BorderStyle=1,Outline=1.2,Shadow=0.5,MarginV=22,Alignment=2"
    sub_arg = SUBS.replace("\\", "/").replace(":", "\\:")
    vf = f"subtitles='{sub_arg}':force_style='{style}',format=yuv420p"
    run([FF, "-y", "-i", pics, "-i", mixwav, "-vf", vf, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", "251", "-movflags", "+faststart", master])
    print("[master]", round(os.path.getsize(master) / 1048576, 1), "MB")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "clips"):
        make_clips(); build_still_clips(); build_split(); build_morph()
    if mode in ("all", "acts"):
        build_acts()
    if mode in ("all", "final"):
        build_final()
