# -*- coding: utf-8 -*-
"""拼接五幕旁白字幕 → exports/subtitles/final.srt（按成片全局时间轴）"""
import io, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = os.path.join(ROOT, "exports", "audio", "vo")
OUT = os.path.join(ROOT, "exports", "subtitles"); os.makedirs(OUT, exist_ok=True)

# 幕全局起点 / 各幕旁白在幕内的起始延迟（秒）
ACTS = [(1, 0.0, 3.2), (2, 30.0, 4.0), (3, 90.0, 3.3), (4, 146.0, 3.2), (5, 218.0, 3.3)]

def parse(txt):
    blocks = re.split(r"\n\s*\n", txt.strip())
    out = []
    for b in blocks:
        ls = [l for l in b.splitlines() if l.strip()]
        if len(ls) < 3 or "-->" not in ls[1]:
            continue
        a, z = [x.strip() for x in ls[1].split("-->")]
        def sec(t):
            h, m, rest = t.split(":"); s, ms = rest.split(",")
            return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0
        out.append((sec(a), sec(z), " ".join(ls[2:]).strip()))
    return out

def fmt(t):
    t = max(0.0, t); ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

lines = []
idx = 0
for n, g, delay in ACTS:
    raw = io.open(os.path.join(VO, f"act{n}.srt"), encoding="utf-8").read()
    for a, z, text in parse(raw):
        idx += 1
        lines.append(f"{idx}\n{fmt(g + delay + a)} --> {fmt(g + delay + z)}\n{text}\n")
io.open(os.path.join(OUT, "final.srt"), "w", encoding="utf-8").write("\n".join(lines))
print("subs:", idx, "条 →", os.path.join(OUT, "final.srt"))
