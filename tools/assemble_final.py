# -*- coding: utf-8 -*-
"""成片总装 v2 —— 按「逐句旁白时间轴」切镜（修讲解与画面错位）。

数据来源：exports/audio/vo/actN.srt（edge-tts 逐句时间）× 各幕起点/延迟。
每个镜头段的帧数按句子的起止帧硬对齐；总帧数 6024 = 251 s × 24 fps。
用法: python tools/assemble_final.py [clips|acts|final|all]
"""
import os, subprocess, sys, time, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = "D:/ffmpeg/bin/ffmpeg.exe"
EX = "exports"
F2 = os.path.join(EX, "film2")
CARDS = os.path.join(EX, "cards")
VO = os.path.join(EX, "audio", "vo")
SUBS = os.path.join(EX, "subtitles", "final.srt")
WORK = os.path.join(EX, "_v2"); os.makedirs(os.path.join(WORK, "seg"), exist_ok=True); os.makedirs(os.path.join(WORK, "act"), exist_ok=True)
FPS, W, H = 24, 1920, 1080
FONT = "C\\:/Windows/Fonts/msyh.ttc"

ACT_START = [0, 30, 90, 146, 218]          # 秒：A4 = 72 s，A5 = 33 s
ACT_FRAMES = [720, 1440, 1344, 1728, 792]  # 30 + 60 + 56 + 72 + 33 = 251 s
VO_DELAY = [3.2, 4.0, 3.3, 3.2, 3.3]
ENC = ["-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "24"]

def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        print("CMD FAIL:", " ".join(cmd)[:240]); print(r.stdout.decode("utf-8", "ignore")[-1200:]); raise SystemExit(1)
    return r.stdout.decode("utf-8", "ignore")

def probe(path):
    t = subprocess.run([FF, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode("utf-8", "ignore")
    d = t.split("Duration: ")[1].split(",")[0].strip()
    h, m, s = d.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)

def cap(text):
    t = text.replace(":", "\\:").replace("'", "\\'")
    return (f"drawbox=x=64:y=54:w=10:h=64:color=0xC67C44:t=fill,"
            f"drawbox=x=74:y=54:w=iw-74:h=64:color=black@0.42:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{t}':fontcolor=0xF4EFE6:fontsize=40:x=108:y=66:shadowcolor=black@0.6:shadowx=2:shadowy=2")

SEG_OUT = {}
def seg_frames(key, shot, start, n, caption=None):
    """3D 镜头：从 exports/film2/<shot>/f_%05d.png 第 start 帧起取 n 帧。"""
    if key in SEG_OUT: return SEG_OUT[key]
    out = os.path.join(WORK, "seg", key + ".mp4")
    vf = (cap(caption) + "," if caption else "") + "format=yuv420p"
    run([FF, "-y", "-framerate", "24", "-start_number", str(start), "-i", os.path.join(F2, shot, "f_%04d.png"),
         "-frames:v", str(n), "-vf", vf] + ENC + [out])
    SEG_OUT[key] = out; print(f"[seg] {key} <= {shot}[{start}..{start+n-1}] {n}f {probe(out):.3f}s", flush=True); return out

def seg_still(key, png, n, fade_in=0.0, fade_out=0.0, zoom=None):
    if key in SEG_OUT: return SEG_OUT[key]
    out = os.path.join(WORK, "seg", key + ".mp4"); dur = n / FPS
    vf = []
    if zoom:
        z0, z1 = zoom
        vf.append(f"scale=1920:1080,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24")
    else:
        vf.append("scale=1920:1080,fps=24")
    if fade_in > 0: vf.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out > 0: vf.append(f"fade=t=out:st={dur - fade_out:.3f}:d={fade_out}")
    vf.append("format=yuv420p")
    run([FF, "-y", "-loop", "1", "-framerate", "24", "-t", f"{dur:.4f}", "-i", png, "-vf", ",".join(vf), "-frames:v", str(n)] + ENC + [out])
    SEG_OUT[key] = out; print(f"[still] {key} {n}f {probe(out):.3f}s", flush=True); return out

def seg_split(key, card, shot, n, pip_color="0xC67C44"):
    """源码卡 + 画中画（右下 560×315，取自某 3D 镜头前 n 帧）。"""
    if key in SEG_OUT: return SEG_OUT[key]
    out = os.path.join(WORK, "seg", key + ".mp4"); dur = n / FPS
    fc = (f"[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=560:315,pad=566:321:3:3:color={pip_color}[p];"
          f"[0:v]scale=1920:1080[b];[b][p]overlay=1345:518:enable='between(t,0,{dur:.3f})',format=yuv420p[v]")
    run([FF, "-y", "-loop", "1", "-framerate", "24", "-t", f"{dur:.4f}", "-i", card,
         "-framerate", "24", "-start_number", "1", "-i", os.path.join(F2, shot, "f_%04d.png"),
         "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n)] + ENC + [out])
    SEG_OUT[key] = out; print(f"[split] {key} {n}f {probe(out):.3f}s", flush=True); return out

def seg_morph(key, n):
    """7 档形变静帧 xfade 溶解为 n 帧。"""
    if key in SEG_OUT: return SEG_OUT[key]
    out = os.path.join(WORK, "seg", key + ".mp4"); D = n / FPS; fx = 0.8; d = (D + 6 * fx) / 7
    ins = []
    for i in range(1, 8):
        ins += ["-loop", "1", "-framerate", "24", "-t", f"{d:.4f}", "-i", os.path.join(CARDS, f"act4_morph_{i:02d}.png")]
    fc = "".join(f"[{k}:v]fps=24,format=yuv420p,settb=AVTB[v{k}];" for k in range(7))
    prev = "[v0]"
    for k in range(1, 7):
        fc += f"{prev}[v{k}]xfade=transition=fade:duration={fx}:offset={k * (d - fx):.3f}[x{k}];"
        prev = f"[x{k}]"
    fc += f"{prev}format=yuv420p[vout]"
    run([FF, "-y"] + ins + ["-filter_complex", fc, "-map", "[vout]", "-frames:v", str(n)] + ENC + [out])
    SEG_OUT[key] = out; print(f"[morph] {key} {n}f {probe(out):.3f}s", flush=True); return out

def concat(files, out, tmp):
    with open(tmp, "w", encoding="utf-8") as f:
        for x in files: f.write(f"file '{os.path.abspath(x).replace(os.sep, '/')}'\n")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", tmp, "-c", "copy", out])

# ══════════════════ 分镜表（帧号与逐句旁白对齐）══════════════════
def build_clips():
    C = lambda n: os.path.join(CARDS, n + ".png")
    # ── 第 1 幕 0–30 s：片头 3.0 s → 360° 环绕 27 s（旁白 3.30–27.24 全程落在环绕上）
    seg_still("a1_title", C("act1_title"), 72, fade_in=0.5, fade_out=0.4)
    seg_frames("a1_orbit", "orbit360", 1, 648, "360° 环绕 · 全站 32 个零件 · 235 万三角面")
    # ── 第 2 幕 30–90 s：章节 3.58 s ▸ 环体 15.9 s ▸ 轭环滚轮 15.54 s ▸ 温室 18.46 s ▸ 火箭 6.5 s
    seg_still("a2_ch", C("act2_ch"), 86, fade_in=0.4, fade_out=0.35)
    seg_frames("a2_ring", "ringlab", 1, 382, "核心 · 居住环 Ø65 m 悬高 55 m · 每分 3.2 圈补足火星重力")
    seg_frames("a2_yoke", "yoke", 1, 373, "创新① 塔托轭环 · 轭环压滚轮 —— 塔只承重，不卡死转环")
    seg_frames("a2_gh", "ghpush", 1, 443, "创新② 2V 测地线温室 · 80 个三角面 · 杆长差不到百分之三")
    seg_frames("a2_rocket", "rocket", 1, 156, "发射区 · 返回火箭 + 离子推进动力段")
    # ── 第 3 幕 90–146 s：章节 ▸ 俯冲 ▸ 火星车/制氧站 ▸ 温室内叶菜 ▸ 光伏 ▸ 气象站 ▸ 大碟 ▸ 滴灌/叶菜 ▸ 舱外严酷 ▸ 火箭
    seg_still("a3_ch", C("act3_ch"), 80, fade_in=0.4, fade_out=0.3)
    seg_frames("a3_dive", "dive", 1, 86, "俯冲 · 全站空间关系：环心居中，六区放射")
    seg_frames("a3_isru", "isru", 1, 287, "ISRU 制氧站 · 六轮火星车 · 机械臂采样 · 低温管路")
    seg_frames("a3_ghi1", "ghinside", 1, 111, "温室内 · 664 株叶菜 · 三层水培架")
    seg_frames("a3_solar", "solar", 1, 62, "光伏翼阵 · 自动对日")
    seg_frames("a3_weather", "weather", 1, 86, "气象站 · 三杯风速计 · 温湿压百叶箱")
    seg_frames("a3_dish", "dish", 1, 152, "抛物面天线 Ø120 mm · 三柱桁架 · X 波段增益 61.3 倍 ≈ 17.9 dBi")
    seg_frames("a3_ghi2", "ghinside", 112, 152, "每一层托盘 · 滴灌管 · 嫩叶一直绿到穹顶脚下")
    seg_frames("a3_pano", "pano", 1, 159, "舱外 · 白天 −20 ℃ / 夜里 −80 ℃ · 每个舱室都要经受这样的循环")
    seg_frames("a3_rocket2", "rocket2", 1, 169, "发射区 · 返回火箭随时准备点火升空")
    # ── 第 4 幕 146–218 s（72 s）：章节 ▸ 架构① ▸ Hoop 卡+轭环画中画 ▸ 架构② ▸ strut 卡+火箭画中画 ▸ 形变 ▸ 终端 ▸ 金句
    seg_still("a4_ch", C("act4_ch"), 79, fade_in=0.4, fade_out=0.3)
    seg_still("a4_arch1", C("act4_arch"), 291, fade_in=0.35, zoom=(1.0, 1.045))
    seg_split("a4_code1", C("act4_code1"), "yoke", 122, "0x80B0E2")
    seg_still("a4_arch2", C("act4_arch"), 110, zoom=(1.05, 1.0))
    seg_split("a4_code2", C("act4_code2"), "rocket2", 214, "0xE0A050")
    seg_morph("a4_morph", 444)
    seg_still("a4_cli", C("act4_cli"), 212, zoom=(1.0, 1.035))
    seg_still("a4_summary", C("act4_summary"), 256, zoom=(1.0, 1.045), fade_out=0.9)
    # ── 第 5 幕 218–251 s（33 s）：章节 ▸ 三步使用说明 ▸ 六宫格成果 ▸ 落版
    seg_still("a5_ch", C("act5_ch"), 82, fade_in=0.4, fade_out=0.3)
    seg_still("a5_usage", C("act5_usage"), 230, zoom=(1.0, 1.032))
    seg_still("a5_outputs", C("act5_outputs"), 197, zoom=(1.03, 1.0))
    seg_still("a5_end", C("act5_end"), 283, fade_in=0.6, fade_out=1.4)

PLAN = {
    1: ["a1_title", "a1_orbit"],
    2: ["a2_ch", "a2_ring", "a2_yoke", "a2_gh", "a2_rocket"],
    3: ["a3_ch", "a3_dive", "a3_isru", "a3_ghi1", "a3_solar", "a3_weather", "a3_dish", "a3_ghi2", "a3_pano", "a3_rocket2"],
    4: ["a4_ch", "a4_arch1", "a4_code1", "a4_arch2", "a4_code2", "a4_morph", "a4_cli", "a4_summary"],
    5: ["a5_ch", "a5_usage", "a5_outputs", "a5_end"],
}

def build_acts():
    for i in range(1, 6):
        files = [SEG_OUT[k] for k in PLAN[i]]
        out = os.path.join(WORK, "act", f"act{i}.mp4")
        concat(files, out, os.path.join(WORK, "act", f"act{i}.txt"))
        cur = probe(out); target = ACT_FRAMES[i - 1] / FPS
        print(f"[act{i}] {cur:.3f}s / 目标 {target:.3f}s  (帧 {ACT_FRAMES[i-1]})", flush=True)
        if abs(cur - target) > 0.06:
            fixed = out + ".fit.mp4"
            if cur < target:
                run([FF, "-y", "-i", out, "-vf", f"tpad=stop_mode=clone:stop_duration=1.0,trim=end_frame={ACT_FRAMES[i-1]},setpts=PTS-STARTPTS,format=yuv420p", "-an", "-r", "24"] + ENC + [fixed])
            else:
                run([FF, "-y", "-i", out, "-vf", f"trim=end_frame={ACT_FRAMES[i-1]},setpts=PTS-STARTPTS", "-an", "-r", "24"] + ENC + [fixed])
            os.replace(fixed, out); print(f"   fit -> {probe(out):.3f}s", flush=True)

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
    pics = os.path.join(WORK, "picture.mp4")
    concat([os.path.join(WORK, "act", f"act{i}.mp4") for i in range(1, 6)], pics, os.path.join(WORK, "acts.txt"))
    print("[picture]", probe(pics), "s")
    bgm = build_bgm()
    ins = []; fc = ""
    for i in range(1, 6):
        ins += ["-i", os.path.join(VO, f"act{i}.mp3")]
        ms = int(round((ACT_START[i - 1] + VO_DELAY[i - 1]) * 1000))
        fc += f"[{i-1}:a]aresample=44100,volume=1.9,adelay={ms}|{ms}[a{i}];"
    ins += ["-i", bgm]
    fc += "".join(f"[a{i}]" for i in range(1, 6)) + "[5:a]amix=inputs=6:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[amix]"
    mixwav = os.path.join(EX, "audio", "mix.wav")
    run([FF, "-y"] + ins + ["-filter_complex", fc, "-map", "[amix]", "-t", "251", "-ar", "48000", mixwav])
    master = os.path.join(WORK, "master.mp4")
    style = "FontName=Microsoft YaHei,FontSize=13,PrimaryColour=&H00F4EFE6,OutlineColour=&H64000000,BorderStyle=1,Outline=1.2,Shadow=0.5,MarginV=22,Alignment=2"
    sub_arg = SUBS.replace("\\", "/").replace(":", "\\:")
    run([FF, "-y", "-i", pics, "-i", mixwav, "-vf", f"subtitles='{sub_arg}':force_style='{style}',format=yuv420p",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", "251", "-movflags", "+faststart", master])
    print("[master]", round(os.path.getsize(master) / 1048576, 1), "MB")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "clips"): build_clips()
    if mode in ("all", "acts", "clips"): build_acts()
    if mode in ("all", "final"): build_final()
