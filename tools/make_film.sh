#!/usr/bin/env bash
# 把 blender/film.py 渲染的五个镜头剪成成片：交叉溶解 + 片头片尾字幕 + 调色
set -e
cd "$(dirname "$0")/.."

FF="D:/ffmpeg/bin/ffmpeg.exe"
FONT="C\\:/Windows/Fonts/msyhbd.ttc"
FILM="exports/film"
OUT="exports/demo_video.mp4"
FPS=24
D=0.7            # 转场时长（秒）

for i in 1 2 3 4 5 6 7; do
  [ -d "$FILM/shot$i" ] || { echo "缺少镜头 $i"; exit 1; }
done

# 每个镜头：PNG → 无转场的 mp4（统一 1920×1080 / 24fps）
for i in 1 2 3 4 5 6 7; do
  "$FF" -y -framerate $FPS -i "$FILM/shot$i/f_%04d.png" \
    -vf "scale=1920:1080:flags=lanczos,format=yuv420p" \
    -c:v libx264 -crf 18 -preset medium "$FILM/seg$i.mp4"
done

# 交叉溶解拼接（5 段）
# 各镜头时长：7 / 7 / 6 / 7 / 7 秒（第 3 个 144 帧）
OFF1=$(awk "BEGIN{printf \"%.3f\", 7-$D}")
OFF2=$(awk "BEGIN{printf \"%.3f\", 14-2*$D}")
OFF3=$(awk "BEGIN{printf \"%.3f\", 20-3*$D}")
OFF4=$(awk "BEGIN{printf \"%.3f\", 27-4*$D}")
OFF5=$(awk "BEGIN{printf \"%.3f\", 32-5*$D}")
OFF6=$(awk "BEGIN{printf \"%.3f\", 37-6*$D}")

"$FF" -y \
  -i "$FILM/seg1.mp4" -i "$FILM/seg2.mp4" -i "$FILM/seg3.mp4" -i "$FILM/seg4.mp4" -i "$FILM/seg5.mp4" \
  -filter_complex "\
[0][1]xfade=transition=fade:duration=$D:offset=$OFF1[v1];\
[v1][2]xfade=transition=fade:duration=$D:offset=$OFF2[v2];\
[v2][3]xfade=transition=fade:duration=$D:offset=$OFF3[v3];\
[v3][4]xfade=transition=fade:duration=$D:offset=$OFF4[v4];\
[v4][5]xfade=transition=fade:duration=$D:offset=$OFF5[v5];\
[v5][6]xfade=transition=fade:duration=$D:offset=$OFF6[v6]" \
  -map "[v6]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$FILM/timeline.mp4"

# 片头 / 片尾字幕 + 调色（轻对比 + 暗角）
T1="drawtext=fontfile='${FONT}':text='赤星前哨 · 火星科研站':fontcolor=0xF2EDE4:fontsize=88:x=(w-text_w)/2:y=h*0.40:alpha='if(lt(t,0.6),0,if(lt(t,1.4),(t-0.6)/0.8,if(lt(t,5.2),1,if(lt(t,6.2),(6.2-t),0))))'"
T2="drawtext=fontfile='${FONT}':text='探秘火星逐梦太空 · 三维设计项目 · 初中组':fontcolor=0xD98A4E:fontsize=38:x=(w-text_w)/2:y=h*0.40+110:alpha='if(lt(t,1.2),0,if(lt(t,2.0),(t-1.2)/0.8,if(lt(t,5.2),1,if(lt(t,6.2),(6.2-t),0))))'"
GRADE="eq=contrast=1.14:brightness=0.015:saturation=1.08:gamma=1.08,vignette=PI/6"

"$FF" -y -i "$FILM/timeline.mp4" -vf "${T1},${T2},${GRADE},format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium "$FILM/graded.mp4"

# 片尾 5 秒
E1="drawtext=fontfile='${FONT}':text='结构与物理校核':fontcolor=0xF2EDE4:fontsize=58:x=(w-text_w)/2:y=h*0.36"
E2="drawtext=fontfile='${FONT}':text='环半径 33.2 m · 3.20 rpm · 环缘 3.72 m/s2':fontcolor=0xC9C2B6:fontsize=32:x=(w-text_w)/2:y=h*0.36+80"
E3="drawtext=fontfile='${FONT}':text='环向应力 0.97 MPa · 屈曲控制 · 滚轮赫兹 250 MPa':fontcolor=0xC9C2B6:fontsize=32:x=(w-text_w)/2:y=h*0.36+130"
E4="drawtext=fontfile='${FONT}':text='七年级 张莫轩 · 指导教师 董红涛':fontcolor=0x8A8F98:fontsize=28:x=(w-text_w)/2:y=h*0.36+210"
"$FF" -y -f lavfi -i "color=c=0x0d0f12:s=1920x1080:d=5:r=$FPS" \
  -vf "${E1},${E2},${E3},${E4},fade=t=in:st=0:d=0.8,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium "$FILM/endcard.mp4"

printf "file '%s'\nfile '%s'\n" "graded.mp4" "endcard.mp4" > "$FILM/concat.txt"
"$FF" -y -f concat -safe 0 -i "$FILM/concat.txt" -c copy -movflags +faststart "$OUT"

SIZE=$(stat -c%s "$OUT")
echo "输出: $OUT  $((SIZE / 1048576)) MB"
