# 赤星前哨 · 火星科研站

> 探秘火星逐梦太空 · 三维设计项目 · 初中组

## AI 接手入口

**把 [AI_START_HERE.md](AI_START_HERE.md) 交给接班 AI 即可。** 它要求自主完成排查、修复、测试与交付，不以常规方案确认打断执行。

- [项目理解与后续执行手册](docs/项目理解与后续执行手册.md)：架构、已知缺陷、步骤和验收标准。
- [核查证据](docs/audit/handoff_evidence.json)：产物大小、SHA-256、模型和视频统计。
- `exports/` 为本地生成目录，通常不随 Git 克隆提供。未生成文件之前，下面的路径是输出位置，不代表仓库已附带产物。

## 设计亮点

- 中心线半径 32.5 m 的旋转居住环：以约 3.23 rpm 作为 **3.72 m/s² 目标加速度**的理论参考；旋转的惯性效应用于模拟重力。实际环体转动、支承与安全性能仍需工程验证。
- 轭环、滚轮、测地线温室、制氧站、火星车、光伏翼阵、通信塔与返回火箭组成可视化基地方案。
- CadQuery 参数化几何：封装杆件、圆周阵列和分区装配，可调整环半径并对照几何变化。
- GLB 可交互查看；另有 STEP、STL 与三视图等项目成果。

## 交付物

- Python 源码：`src/mars_outpost.py`
- 可查看模型：`exports/v3/station.glb`
- 可编辑交换模型：`exports/v3/station.step`
- STL 网格：`exports/v3/station.stl`
- 浏览器查看页：`exports/v3/3D_Viewer.html`（需联网加载 model-viewer）
- 答辩幻灯片：`exports/v3/赤星前哨_答辩汇报.pptx`
- 演示成片：`exports/v3/探秘火星逐梦太空_作品演示视频.mp4`
- 海报：`exports/v3/poster.jpg`
- 新版分镜与配音时间表：`exports/v3/storyboard.md`

## 复现

在项目虚拟环境中执行：

```bash
.venv/Scripts/python.exe src/mars_outpost.py
```

命令会按源码内的生成流程构建 CAD 模型并导出对应成果。Blender 地形与叶菜后期层另见 `blender/overlay.py`。

## 项目范围

这是**概念设计与课堂演示**，不是载人航天器认证设计。旋转人工重力为理论计算目标；生命保障、辐射防护、结构强度、转动连接、材料、热控及操作安全都需要进一步工程设计与验证。
