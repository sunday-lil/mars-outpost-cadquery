# 赤星前哨 · 火星科研站

> 探秘火星逐梦太空 · 三维设计项目 · 初中组　｜　七年级 张莫轩　指导教师 董红涛

**V5 小轮支承版**：把巨型球/滚筒改为底置小直径轮组——径向轮轴、独立轴承座、固定悬臂与斜撑、连续环形跑道。

## 当前交付（Release）

完整成品约 **222 MB**（未压缩），包含演示视频、GLB/STEP/STL、离线 3D 查看器、修正说明与汇报 PPT。
下载：[最新 Release](https://github.com/sunday-lil/mars-outpost-cadquery/releases/latest)

- 演示视频：`探秘火星逐梦太空_作品演示视频.mp4` — **47,585,115 字节 / 4 分 11 秒 / 1080p24 / 6024 帧**
- 三维模型：`station.glb`（35 网格 / 1,530,117 三角面 / 35 材质，无动画轨）、`station.step`、`station.stl`
- 离线查看器：`3D_Viewer.html` + `vendor/model-viewer.min.js` + `start_viewer.py`
- 说明：`支承轮组修正说明.docx`、`设计变更说明.md`、`V5支承轮组修正汇报.pptx`
- 其余：`morph.gif`、`解说.srt`、`storyboard.md`、`bearing_checks.json`、`manifest.json`

## 支承修改要点

- 24 只承重轮，8 组 × 3 轮；展示直径约 1 米，轮轴沿径向、垂直于圆周运动方向。
- 环壳通过连接颈接水平环形跑道；轮面与跑道相切，轮轴进入带孔轴承座，轴承座以悬臂、斜撑回到固定轭环。
- `tools/check_bogies.py` 逐轮检查 24 组：轴向、轮轨接触、轮与轴承座连接、非法体积相交与同组轮间隔。
- 这是静态承重概念，不是工程认证；驱动、侧向限位/防抬升、制造配合、疲劳与热变形未完成设计验证。

## 离线查看模型

解压后进入交付目录运行：

```bash
python start_viewer.py
```

浏览器打开终端显示的 `http://127.0.0.1:8765/3D_Viewer.html`。不要直接双击 HTML（`file://` 会被浏览器跨域策略拦截）。

## 复现源码

唯一参数区在 `src/mars_outpost.py` 顶部；默认 `RING_R=52 mm`，展示比例 `0.625 m/mm`，即中心线半径 32.5 m。

```bash
.venv/Scripts/python.exe src/mars_outpost.py --no-docs --out exports/v5/recheck
.venv/Scripts/python.exe tools/check_bogies.py --export
.venv/Scripts/python.exe -m unittest tests/test_ring_physics.py
```

- 地面旋转环：径向 3.72 m/s² 对应约 3.23 rpm；叠加竖直火星重力后合成约 5.26 m/s²、偏离竖直约 45°；停转仍有火星重力。
- 渲染需 Blender 5.3、地形/叶菜叠加层及可用显存；旧版生成产物与临时帧已按用户要求清理，由 Release 提供成品。
- 文档索引：[滚轮修复V5说明](docs/execution/滚轮修复V5.md)、[项目理解与后续执行手册](docs/项目理解与后续执行手册.md)、[执行状态与验收记录](docs/execution/状态.md)。

本作品为初中组概念设计与课堂演示，不是载人航天器认证设计。
