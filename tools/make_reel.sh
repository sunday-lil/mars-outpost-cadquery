#!/usr/bin/env bash
# 45 秒参赛演示片：定场 → 环绕 → 钻环底 → 温室 → ISRU/火星车 → 升起收束
# 六段运镜均经 --preview 三帧核对后才全量渲染；入点/时长均落在各自镜头长度内
set -e
cd "$(dirname "$0")/.."

FF="D:/ffmpeg/bin/ffmpeg.exe"
FONT="C\\:/Windows/Fonts/msyh.ttc"
FONTB="C\\:/Windows/Fonts/msyhbd.ttc"
C="exports/clips"
T="exports/_reel"
W=1920; H=1080; FPS=24
rm -rf "$T"; mkdir -p "$T"

GRADE="scale=${W}:${H}:flags=lanczos,format=yuv444p,eq=contrast=1.05:saturation=0.94:gamma=1.01,colorbalance=rs=-0.04:bs=0.05:rh=0.05:bh=-0.04,curves=master='0/0.015 0.5/0.53 1/0.97',vignette=PI/4.5,noise=alls=3:allf=t+u,format=yuv420p"
ENC="-c:v libx264 -crf 20 -maxrate 6M -bufsize 12M -preset medium"

# ── 片头 4 s ──
T1="drawtext=fontfile='${FONTB}':text='赤星前哨 · 火星科研站':fontcolor=0xF4EFE6:fontsize=72:x=(w-text_w)/2:y=h*0.42:alpha='if(lt(t,0.4),0,if(lt(t,1.0),(t-0.4)/0.6,if(lt(t,3.2),1,if(lt(t,4.0),(4.0-t)/0.8,0))))'"
T2="drawtext=fontfile='${FONT}':text='探秘火星逐梦太空 · 三维设计项目 · 初中组':fontcolor=0xC0763F:fontsize=34:x=(w-text_w)/2:y=h*0.42+96:alpha='if(lt(t,0.8),0,if(lt(t,1.4),(t-0.8)/0.6,if(lt(t,3.2),1,if(lt(t,4.0),(4.0-t)/0.8,0))))'"
T3="drawtext=fontfile='${FONT}':text='CadQuery 参数化建模 · 235 万面 · 60 秒重建':fontcolor=0x8C8578:fontsize=26:x=(w-text_w)/2:y=h*0.42+160:alpha='if(lt(t,1.2),0,if(lt(t,1.8),(t-1.2)/0.6,if(lt(t,3.2),1,if(lt(t,4.0),(4.0-t)/0.8,0))))'"
"$FF" -y -f lavfi -i "color=c=0x0E1116:s=${W}x${H}:d=4:r=${FPS}" -vf "${T1},${T2},${T3},noise=alls=5:allf=t+u,format=yuv420p" $ENC "$T/s0.mp4"

# ── 镜头表：源 / 入点 / 时长 / 输出 ──
SEGS=(
  "shot1.mp4 0.0 5.6 s1"
  "shot2.mp4 0.0 4.6 s2"
  "shot3.mp4 0.3 5.4 s3"
  "shot4.mp4 0.4 5.6 s4"
  "shot5.mp4 0.3 5.2 s5"
  "shot6.mp4 0.3 5.6 s6"
)
for row in "${SEGS[@]}"; do
  set -- $row
  "$FF" -y -ss "$2" -i "$C/$1" -t "$3" -vf "$GRADE" -an $ENC "$T/$4.mp4"
done

# ── 片尾 5 s ──
E1="drawtext=fontfile='${FONTB}':text='环半径 33.2 m　·　3.20 rpm　·　环缘 3.72 m/s²':fontcolor=0xF4EFE6:fontsize=44:x=(w-text_w)/2:y=h*0.44"
E2="drawtext=fontfile='${FONT}':text='环向应力 0.97 MPa　·　滚轮赫兹 250 MPa　·　屈曲安全系数 6':fontcolor=0x9A9384:fontsize=26:x=(w-text_w)/2:y=h*0.44+96"
E3="drawtext=fontfile='${FONT}':text='七年级　张莫轩　·　指导教师　董红涛':fontcolor=0x6E6A61:fontsize=24:x=(w-text_w)/2:y=h*0.44+180"
"$FF" -y -f lavfi -i "color=c=0x0E1116:s=${W}x${H}:d=5:r=${FPS}" -vf "${E1},${E2},${E3},noise=alls=5:allf=t+u,format=yuv420p" $ENC "$T/s7.mp4"

# ── 8 段 / 7 次交叉溶解（偏移 = 累计时长 − i×0.5）──
$FF -y \
  -i "$T/s0.mp4" -i "$T/s1.mp4" -i "$T/s2.mp4" -i "$T/s3.mp4" \
  -i "$T/s4.mp4" -i "$T/s5.mp4" -i "$T/s6.mp4" -i "$T/s7.mp4" \
  -filter_complex "\
[0][1]xfade=transition=fade:duration=0.5:offset=3.500[v1];\
[v1][2]xfade=transition=fade:duration=0.5:offset=8.600[v2];\
[v2][3]xfade=transition=fade:duration=0.5:offset=13.200[v3];\
[v3][4]xfade=transition=fade:duration=0.5:offset=18.100[v4];\
[v4][5]xfade=transition=fade:duration=0.5:offset=23.200[v5];\
[v5][6]xfade=transition=fade:duration=0.5:offset=27.900[v6];\
[v6][7]xfade=transition=fade:duration=0.5:offset=32.500[v7]" \
  -map "[v7]" $ENC -pix_fmt yuv420p "$T/picture.mp4"

# ── 声音：48 Hz 铺底 + 低通棕噪，−26 dB 左右 ──
$FF -y -f lavfi -i "sine=frequency=48:duration=60" -f lavfi -i "anoisesrc=d=60:c=brown:a=0.2" \
  -filter_complex "[0]volume=0.30[a0];[1]lowpass=f=200,volume=0.08[a1];[a0][a1]amix=inputs=2:duration=shortest,afade=t=in:d=3,afade=t=out:st=30:d=7[au]" \
  -map "[au]" -c:a aac -b:a 96k "$T/bed.m4a"

$FF -y -i "$T/picture.mp4" -i "$T/bed.m4a" -c:v copy -c:a copy -shortest -movflags +faststart "exports/demo_video.mp4"
SIZE=$(stat -c%s exports/demo_video.mp4)
echo "输出: exports/demo_video.mp4  $((SIZE / 1048576)) MB"
$FF -i exports/demo_video.mp4 2>&1 | grep -E "Duration" | head -1
