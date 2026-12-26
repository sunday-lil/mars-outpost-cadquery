# 赤星前哨 · 火星科研站

> 探秘火星逐梦太空 · 三维设计项目 · 初中组　｜　七年级 张莫轩　指导教师 董红涛

**V4 修正版**：统一参数口径与科学说明；修复滚轮与环壳脱开；新增可编辑答辩 PPT、离线 3D 查看器与完整验证证据。

![七档参数对照](exports/v4/morph.gif)

## 核心事实（与源码、文档、PPT 同源）

| 项目 | 数值 / 说明 |
|---|---|
| 建模单位 | CAD 为模型 mm，展示比例 1 模型 mm = 0.625 m |
| 居住环 | 中心线半径 32.5 m，环管外径 16.25 m，环心高 46.25 m，外径 81.25 m |
| 径向人工重力目标 | 3.72 m/s² 对应约 3.23 rpm（仅径向向心加速度目标） |
| 火星地面合成 | 3.23 rpm 时竖直火星重力 3.72 m/s² 与径向惯性效应合成约 5.26 m/s²、偏离竖直约 45° |
| 停转后 | 径向效应消失，但火星重力仍为 3.72 m/s²；不再宣称“停转就无重力” |
| 滚轮接触 | 8 组 × 3 排 = 24 只，按环管与轭环弦杆相切方程求解；CAD 实测接触间隙 < 1e-4 模型 mm |
| 网格 | 33 网格 / 约 150.6 万三角面 / 33 材质，GLB 无动画轨；旋转环为概念机构 |

> 本作品是**初中组概念设计与课堂演示**，不是载人航天器认证设计；滚轮仅做几何接触验证，摩擦、驱动、疲劳、热控与辐射防护仍需工程研究。

## 交付物（`exports/v4/`）

- `station.glb`：查看模型（约 62 MB）
- `station.step`：可编辑 CAD 交换模型（约 15.5 MB）
- `station.stl`：高精度整体网格（约 93 MB）
- `3D_Viewer.html` + `vendor/model-viewer.min.js` + `start_viewer.py`：**离线 3D 查看器**
- `赤星前哨_答辩汇报.pptx`：9 页可编辑答辩 PPT（含讲稿备注）
- `作品创作说明_探秘火星逐梦太空_修订版.docx`：事实修订后的 Word 说明
- `探秘火星逐梦太空_作品演示视频.mp4`：4 分 11 秒 / 1080p24 / 47,588,355 字节
- `poster.jpg`、`morph.gif`：海报与七档参数形变动图

### 打开 3D 模型

不要直接双击 HTML（浏览器会以 `file://` 拦截 GLB）。在 `exports/v4/` 目录运行：

```bash
python start_viewer.py
```

浏览器打开终端显示的 `http://127.0.0.1:8765/3D_Viewer.html`；拖拽旋转、滚轮缩放，关闭终端即停止。

### 复现模型

```bash
.venv/Scripts/python.exe src/mars_outpost.py --no-docs --out exports/v4/recheck
```

唯一的参数区在 `src/mars_outpost.py` 顶部；`tools/verify_mounts.py` 检查机械臂、天线座、制氧站管路及 24 只滚轮接触；`docs/project_facts.json` 是文档/PPT/视频共用的数据基线。

## AI 接手入口

- [AI 自主接手执行令](AI_START_HERE.md)
- [项目理解与后续执行手册](docs/项目理解与后续执行手册.md)
- [本轮核查证据](docs/audit/handoff_evidence.json)
- [执行状态与验收记录](docs/execution/状态.md)

详细制作与验收说明见 `docs/execution/验收记录.md`。
