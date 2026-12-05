#!/usr/bin/env bash
# 生成参赛演示视频：字幕卡 + 定片缓推 + 环绕片段 → exports/demo_video.mp4
# 要求：≤ 50 MB、≤ 5 分钟、1080p
set -e
cd "$(dirname "$0")/.."

FF="D:/ffmpeg/bin/ffmpeg.exe"
FONT="C\\:/Windows/Fonts/msyhbd.ttc"
EX="exports"
TMP="$EX/_video"
rm -rf "$TMP"; mkdir -p "$TMP"

W=1920
H=1080
FPS=30
VT="format=yuv420p"

# 片头字幕卡
D1="drawtext=fontfile='${FONT}':text='赤星前哨 · 火星科研站':fontcolor=0xE8E2D8:fontsize=96:x=(w-text_w)/2:y=(h-text_h)/2-70"
D2="drawtext=fontfile='${FONT}':text='探秘火星逐梦太空 · 三维设计项目 · 初中组':fontcolor=0xB45F2A:fontsize=42:x=(w-text_w)/2:y=(h-text_h)/2+50"
D3="drawtext=fontfile='${FONT}':text='CadQuery 参数化建模 · Blender 渲染':fontcolor=0x8A8F98:fontsize=32:x=(w-text_w)/2:y=(h-text_h)/2+130"
"$FF" -y -f lavfi -i "color=c=0x0e1014:s=${W}x${H}:d=7:r=${FPS}" -vf "${D1},${D2},${D3},${VT}" -c:v libx264 -crf 22 "$TMP/01.mp4"

# 片尾字幕卡
E1="drawtext=fontfile='${FONT}':text='结构与物理校核':fontcolor=0xE8E2D8:fontsize=64:x=(w-text_w)/2:y=h/2-160"
E2="drawtext=fontfile='${FONT}':text='环半径 33.2 m · 3.20 rpm · 环缘 3.72 m/s2':fontcolor=0xB8B2A6:fontsize=34:x=(w-text_w)/2:y=h/2-50"
E3="drawtext=fontfile='${FONT}':text='环向应力 0.97 MPa · 屈曲控制 · 滚轮赫兹 250 MPa':fontcolor=0xB8B2A6:fontsize=34:x=(w-text_w)/2:y=h/2+20"
E4="drawtext=fontfile='${FONT}':text='7 年级学生作品 · 指导教师 董红涛':fontcolor=0x8A8F98:fontsize=30:x=(w-text_w)/2:y=h/2+120"
"$FF" -y -f lavfi -i "color=c=0x0e1014:s=${W}x${H}:d=7:r=${FPS}" -vf "${E1},${E2},${E3},${E4},${VT}" -c:v libx264 -crf 22 "$TMP/12.mp4"

# 定片缓推
kenburns() {
  local img="$1" dur="$2" out="$3" z0="$4" z1="$5" frames
  frames=$((dur * FPS))
  "$FF" -y -loop 1 -i "$img" -t "$dur" -r "$FPS" -vf "scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},zoompan=z='${z0}+(${z1}-${z0})*on/${frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=${W}x${H}:fps=${FPS},${VT}" -c:v libx264 -crf 22 "$out"
}

kenburns "$EX/final_overview.png"   9 "$TMP/02.mp4" 1.00 1.12
kenburns "$EX/v4_overview.png"      7 "$TMP/03.mp4" 1.12 1.00
kenburns "$EX/v3_ring.png"          7 "$TMP/04.mp4" 1.00 1.10

# 环绕片段
"$FF" -y -i "$EX/mars_outpost_orbit.mp4" -vf "scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2,${VT}" -r "$FPS" -c:v libx264 -crf 22 "$TMP/05.mp4"

# 温室
kenburns "$EX/shot_gh_outside.png"  8 "$TMP/06.mp4" 1.00 1.12
kenburns "$EX/shot_gh_inside.png"   8 "$TMP/07.mp4" 1.10 1.00

# 其余定片
kenburns "$EX/v4_dome.png"   6 "$TMP/08.mp4" 1.00 1.08
kenburns "$EX/v4_isru.png"   6 "$TMP/09.mp4" 1.00 1.08
kenburns "$EX/v3_site.png"   6 "$TMP/10.mp4" 1.00 1.08
kenburns "$EX/v4_comms.png"  6 "$TMP/11.mp4" 1.00 1.08

# 拼接
: > "$TMP/list.txt"
for f in "$TMP"/[0-9][0-9].mp4; do echo "file '$(basename "$f")'" >> "$TMP/list.txt"; done
"$FF" -y -f concat -safe 0 -i "$TMP/list.txt" -c copy -movflags +faststart "$EX/demo_video.mp4"

SIZE=$(stat -c%s "$EX/demo_video.mp4")
echo "输出: exports/demo_video.mp4  $((SIZE / 1048576)) MB"
rm -rf "$TMP"
