# 赤星前哨 · 火星科研站 (Mars Research Outpost)

基于 **CadQuery** 的参数化三维建模作品（探秘火星逐梦太空 · 智能算法编程类 · 三维设计项目）。

以 2030 年代火星科考前哨站为蓝图，按**功能分区**构建有机连通的综合基地：核心科研区、能源区、通信区、发射区、探测区、环境监测区，连接道路贯穿各区域。


## 结构与物理（v3，u = 3.125）

| 项目 | 数值 | 说明 |
|---|---|---|
| 全站单位 | **u = 3.125**（1 mm = 0.625 m） | 尺寸/位置/间距统一放大，相对方位不变 |
| 居住环 | 外径 81.2 m，环心半径 **R = 33.2 m**，环管 Ø14.8 m | 实测（包围盒 − 管径） |
| 自转速度 | ω = √(a/R) = **3.20 rpm** | 环缘 a = ω²R = 3.72 m/s²（1 g 火星） |
| 环向应力 | σ = ρaR = **0.97 MPa** | Q355 屈服 355 MPa → SF 373（强度非控制项） |
| 屈曲 | σ_cr = 0.6Et/R | 60 mm 壁板：σ_cr = 232 MPa ≫ 0.95 MPa ✓ |
| 甲板拉力 | T = pR = **1.17 MN** | 3 kPa × 12 m 环宽 |
| 地基 | 总重 ≈ 28 MN，需 350 m² | 4 座垫板实给 1960 m²，SF 5.6 |
| 风载 | 尘暴 0.4 kPa，倾覆 24 MN·m | 抗倾覆 700 MN·m，SF 29 |
| 场地 | **1200 m** 见方地形，**半径 420 m 场平垫** | 所有物体落在垫上，陷地 0 个 |

完整计算见 [exports/结构仿真说明.md](exports/结构仿真说明.md)。

## 场景分区与元素

| 分区 | 元素 | 说明 |
|---|---|---|
| **核心科研区** | 旋转居住环 + 科研实验舱 + 加压廊道 | 中空圆环（Stanford Torus 式，R=33.2 m、环管 Ø14.8 m，自转 3.20 rpm 时 a=ω²R=3.72 m/s²）+ 中央轮毂轴 + 6 根辐条、圆柱机身+半球封头、样条扫掠廊道 |
| **能源区** | 太阳能翼阵 | 倾角 = 90° − 太阳高度角（自动对日），银框+蓝片阵列 |
| **通信区** | 深空通信塔 + 大口径抛物面天线 | 三柱桁架 + 抛物面 `z=r²/(4f)` + 法兰圈 + loft 馈源喇叭（谐振腔）+ 三根锥形支撑臂（阶段二集成） |
| **发射区** | 着陆平台 + 返回火箭 + 离子推进器动力段 | 八角平台 + 椭圆弧整流罩 + 24 槽散热格栅 + 收敛-扩张喷管（阶段一集成） |
| **探测区** | 六轮火星车 | 摇臂-转向架悬架 + 差速横杆 + 12 齿抓地轮 + 桅杆双目 + 高增益天线 + 样品架 + 采样机械臂（IK 定位） |
| **环境监测区** | 综合气象站 | 中心主桅杆 + 三杯风速计 + 斯蒂文森百叶箱（内置温湿压探头） |
| **连接网络** | 车辙道路 | 5 条双轨辙带（轨距 2.8 m）+ 5 块 12×8 m 门口铺装，连接所有分区 |

## 元素整合说明

原本散乱的元素已整理为有机整体：

- **天线合并**：大口径抛物面天线（阶段二）直接集成到通信塔顶，替代原来重复的小口径天线——一座塔、一套天线
- **推进器合并**：离子推进器散热格栅 + 收敛-扩张喷管（阶段一）作为火箭动力段集成到发射区，替代重复的化学火箭喷管——一套推进系统
- **新增道路**：连接道路贯穿居住环→实验舱→通信塔→发射区→气象站→能源区→火星车，从散点布局升级为有机连通基地
- **气象站增强**：从单一风速计升级为综合环境监测平台（中心主桅杆 + 斯蒂文森百叶箱，温湿压探头收在箱内）

## 核心算法

- 极坐标放置、三角函数定向斜杆、向心加速度 a=ω²R 的旋转居住环、椭圆参数方程整流罩
- 抛物线 `z = r²/(4f)` 微积分推导 + 旋转成抛物面天线
- 多截面放样 `loft`：两圆截面生成焦点馈源喇叭（内置 Ø8×12mm 谐振腔）与根粗端细的锥形支撑臂
- 斯蒂芬-玻尔兹曼热辐射定律 → 百叶窗散热格栅设计
- CadQuery 批量布尔差集（`cut`）+ Z-Fighting 贯通容差修复
- 随机数撒布岩石（固定种子可复现）+ 禁布区防穿模
- 太阳能板倾角 = 90° − 太阳高度角（自动对日）
- 自研 glTF 2.0 GLB 导出器（仅用 `json` + `struct` 标准库），含 PBR 材质 + 平滑法线 + 太阳光照
- **程序化纹理贴图**：14 种程序化纹理（火星地表/金属面板/太阳能板/火箭壳体/抛物面反射器/车辙路径/火星车漆/车轮胎面/机械臂拉丝/居住环蒙皮/玻璃/金边框/热变色喷管/信标灯罩）+ 4 张粗糙度贴图，26 种材质全部带 `baseColorTexture`；纯标准库 `zlib` PNG 编码嵌入 GLB，另加按高度混入火星尘的顶点色

## 运行

```bash
.venv/Scripts/python.exe src/mars_outpost.py
```

输出（`exports/` 目录）：

| 文件 | 说明 |
|---|---|
| `mars_outpost.step` | 带彩色分层的工程交换文件 |
| `mars_outpost.glb` | Blender 即开即用，含 PBR 材质（自研 glTF 2.0 导出器，仅用标准库） |
| `mars_outpost.stl` | 整体网格 |
| `parabolic_dish_reflector.stl` | 高精度抛物面反射器（深空通信） |
| `view_iso/top/front.svg` | 三视角工程线框图 |

运行时终端输出 X 波段天线增益核算结果（dBi）。

**在线预览**：在项目根目录运行 `python -m http.server`，浏览器打开 `viewer.html`，即可实时旋转查看 `exports/mars_outpost.glb`（含 PBR 材质、环境反射与程序化纹理）。

全站参数化：修改脚本顶部【参数区】常数（如 `SUN_ELEV` 太阳高度角、`DISH_F` 抛物面焦距、`GRILL_SLOTS` 散热槽数），模型自动重建。

## 参数区关键常量

| 参数 | 默认值 | 说明 |
|---|---|---|
| `GRILL_SLOTS` | 24 | 散热格栅槽数 |
| `GRILL_TILT` | 15° | 百叶窗倾斜角（热辐射优化） |
| `GRILL_TOLERANCE` | 1mm | Z-Fighting 贯通容差 |
| `DISH_F` | 45mm | 抛物面焦距 |
| `DISH_D` | 120mm | 天线口径直径 |
| `DISH_WALL` | 2mm | 反射体壁厚 |
| `X_BAND_FREQ` | 8.4 GHz | X 波段中心频率 |

## 依赖

- Python 3.10+
- [CadQuery](https://cadquery.readthedocs.io/)（`pip install cadquery`）

## License

[MIT](LICENSE)

## 模型状态（v3 最终）

| 项 | 数值 |
|---|---|
| 物体总数 | **198**（原始 26 件全部保留 + 桁架与设施细节 + 吸收模块） |
| 集合分组 | `00_ENV_环境` / `01_CORE_原始设施` / `02_STR_结构件` / `03_FAC_设施细节` / `04_REF_人物参照` / `05_TCK_车辙道路` |
| 多边形量级 | GLB 80.1 MB（含测地线穹顶 13.6 万面、作物 9.2 万面） |
| 地形 | 1200 × 1200 m，400×400 段，4 层噪声 + 54 个撞击坑 + 风蚀波纹/砾石材质 |
| 人物比例尺 | 5 名 1.8 m 宇航员（3 站姿 + 2 走姿） |
| 舷窗 | 16 个真挖孔，含内筒（Ø4.4×13 m）与内端自发光灯环 |
| 桁架体系 | 4 座格构塔（Ø1240 主肢）+ **静态支承轭环**（48 段）+ 24 个滚轮 + 回转支承 + 6 根辐条桁架 + 发射服务塔 + 实验舱外挂桁架 + 天线背架 |
| 新增功能区 | 测地线穹顶温室（Ø76 m + 三层水培架 + 792 株弯曲叶片叶菜 + 滴灌主管/滴头 + 托盘托架，成行成垄）、ISRU 制氧站（Ø80 m + 散热/放空/管桥）、6 段低温管路 |

## 质量检查（三轮，脚本可复跑）

| 轮次 | 脚本 | 覆盖 | 结果 |
|---|---|---|---|
| r7 基础 | `blender/bug_hunt.py` | 22 项：零面积面 / 重复顶点 / 松散几何 / 法线 / 陷地 / 悬空 / 重叠 / 材质槽 / 命名 / 相机 | 379 → **33**（余项均为开放壳体非流形边） |
| r8 进阶 | `blender/bug_hunt2.py` | 自相交（BVH 三角级）/ UV 覆盖 / 拓扑一致性 / 渲染一致性 | 5 类真实缺陷已修，自相交 92 → **11**（全为接触/体积/装配） |
| r9 深度 | `blender/bug_hunt3.py` + `swatch.py` | 孤岛翻转面 / 弦高误差 / 倒角超限 / 同材质色差 | 翻转面 132 → **0**；弦高超标 **0**；同材质同朝向色差 **0.00** |

报告：`exports/qa_deep.json`、`qa_advanced.json`、`qa_deep3.json`、`qa_swatch.json`。

## 产物与复现

| 文件 | 说明 |
|---|---|
| `exports/mars_outpost.glb` | 原始 CAD 导出（CadQuery 生成） |
| `exports/mars_outpost_v3.glb` | **最终模型**（69.0 MB，210 物体） |
| `exports/mars_outpost_orbit.mp4` | **环绕动画** 8 s / 1920×1080 / 30 fps / 13.6 MB |
| `exports/v3_hero.png` / `v3_ring.png` / `v3_site.png` | 白天三视 |
| `exports/v3_dusk.png` / `v3_dusk_ring.png` | 黄昏版 |
| `docs/结构仿真说明.md` | 结构与物理校核全文（含 QA 三轮记录） |
| `docs/作品创作说明_探秘火星逐梦太空.docx` | **参赛必交文档**（由 `src/mars_outpost.py` 生成） |
| `docs/提交清单.md` | 提交材料清单与提交前检查表 |
| `docs/演示视频脚本.md` | 演示视频分镜脚本 |

复现流程（需要 Blender 5.3，脚本均在 `blender/`）：

```bash
# ① 基准：单位 u=3.125 + 布局体检 + 地形场平
blender -b -P blender/v3_stage1.py
# ② 环体细节 + 三点布光
blender -b blender/habitat_v3_s1.blend -P blender/v3_stage3.py
# ③ 材质 + 设施细节 + 尘暴体积光
blender -b blender/habitat_v3_s5.blend -P blender/v3_stage5.py
# ④ 地形风蚀 + 舷窗内景 + 人物比例尺
blender -b blender/habitat_v3_s6.blend -P blender/v3_stage6.py
# ⑤ 车辙 + 手写火星天空 + 走姿人物
blender -b blender/habitat_v3_s7.blend -P blender/v3_stage7.py
# ⑥ 辙带接门口 + 集合分组
blender -b blender/habitat_v3_s8.blend -P blender/v3_stage8.py
# ⑦ 桁架体系 + 资料模块吸收 + 细化 + 轮毂承台
blender -b blender/habitat_final.blend -P blender/truss_build.py
blender -b blender/habitat_final.blend -P blender/ref_import.py
blender -b blender/habitat_final.blend -P blender/detail_pass2.py
blender -b blender/habitat_final.blend -P blender/hub_pedestal.py
# ⑧ 三轮缺陷扫描 + 定点修复 + 导出
blender -b blender/habitat_final.blend -P blender/bug_hunt.py
blender -b blender/habitat_final.blend -P blender/bug_hunt2.py
blender -b blender/habitat_final.blend -P blender/bug_hunt3.py
blender -b blender/habitat_final.blend -P blender/fix_round2.py
blender -b blender/habitat_final.blend -P blender/qa3.py
# ⑨ 出图
blender -b blender/habitat_final.blend -P blender/shots_v3c.py
blender -b blender/habitat_final.blend -P blender/shots_v4.py
```

## 参赛信息

| 项 | 内容 |
|---|---|
| 赛事 | 河北省中小学「人工智能 +」科学教育实践活动 · 探秘火星逐梦太空 |
| 赛项 | 三维设计项目（初中组，代码编程 + 三维模型综合制作） |
| 必交材料 | 可编辑源文件（`mars_outpost.py` / `.step` / `.blend`）+ Word 版作品创作说明 |
| 选交材料 | MP4 演示视频（≤50 MB，≤5 分钟） |
| 提交时间 | 12 月中旬线上提交 |

生成参赛文档：`.venv/Scripts/python.exe make_entry_docs.py`


## 环境与版本

| 组件 | 版本 | 说明 |
|---|---|---|
| Blender | 5.3.0 | 建模收尾、渲染、导出 |
| Python（`.venv`） | 3.12.14 | 项目专用环境，2026-09-05 创建 |
| cadquery | **2.8.0** | 参数化建模核心（最新版） |
| cadquery-ocp | **7.9.3.1.1** | OCCT 绑定；**不能升 8.0**，cadquery 2.8 的依赖写明 `<8.0` |
| numpy / scipy | 2.5.5 / 1.18.1 | — |
| pillow / python-docx | 13.0.0 / 1.2.0 | 生成参赛文档与缩图 |
| trame / trame-server | 4.0.0 / 4.1.3 | cadquery 可视化子模块依赖 |
| uv | **0.13.10** | 包管理，工程内副本 `_tools/uv.exe` |
| ffmpeg | 系统安装 | 渲染 PNG 序列合成 MP4 |

依赖锁定在 `requirements.txt`，回滚点 `requirements-before-2026-11-29.txt`：

```powershell
# 复现环境
uv pip install -r requirements.txt --python .venv\Scripts\python.exe
# 回滚到升级前
uv pip install -r requirements-before-2026-11-29.txt --python .venv\Scripts\python.exe
```

> **OCP 8.0 说明**：`cadquery-ocp` 最新是 8.0.1.1.0（OCCT 8），但 cadquery 2.8.0 依赖写死 `<8.0`，
> 装了会直接起不来。OCP 8 目前服务于 **build123d 0.13+** 与直接使用 OCCT 绑定的项目，
> cadquery 需等下一版适配。

## 目录结构

```
CD-CDITOR/
├─ src/
│   └─ mars_outpost.py       ← 单文件工程（2684 行）：参数 + 几何 + 设施 + 导出 + 文档
├─ docs/
│   ├─ README.md
│   ├─ 结构仿真说明.md           19 节结构与物理校核
│   ├─ 提交清单.md               参赛材料清单
│   ├─ 改造计划.md               改造过程记录
│   ├─ 演示视频脚本.md           分镜脚本（自动生成）
│   ├─ 作品创作说明_探秘火星逐梦太空.docx   参赛必交
│   ├─ 作品创作说明.docx         通用版（自动生成）
│   └─ LICENSE
├─ blender/
│   ├─ build_scene.py        ← Blender 单入口：一条命令跑完 13 个阶段 + 出图
│   ├─ v3_stage1/3/5/6/7/8.py    建模流水线各阶段
│   ├─ truss_build.py  ref_import.py  detail_pass2.py  structure_fix.py
│   ├─ crops_build2.py  hub_pedestal.py  rocket_ground.py  nozzle_fix.py
│   ├─ bug_hunt.py / 2 / 3  support_audit.py  qa3.py     质检
│   ├─ shots_v3c.py  shots_v4.py  shots_dome2.py  orbit_own.py   出图
│   └─ habitat_final.blend   终态工程（本地，不入库）
├─ exports/                 产物（本地，不入库）
│   ├─ mars_outpost.step / .stl / .glb     CAD 导出
│   ├─ mars_outpost_v3.glb                 最终高模（198 物体）
│   ├─ 赤星前哨_火星科研站.blend            参赛工程副本
│   ├─ mars_outpost_orbit.mp4              环绕动画
│   ├─ v3_*.png / v4_*.png                 定片
│   ├─ view_*.svg                          三视图
│   └─ qa_*.json                           质检报告
├─ tools/
│   ├─ requirements.txt              依赖锁定
│   └─ requirements-before-2026-11-29.txt  回滚点
├─ 参考资料/                 本地，不入库（教学素材 + 技能包 + 规则）
└─ _tools/                   本地，不入库（uv.exe）
```

## 一键运行

模型本体（全部结构 / 设施 / 材质）由 **CadQuery 直接出高模**；Blender 只补 CAD 做不了的两件事（地形、叶菜）并出动画。

```bash
# ① 建模 → 高模 GLB（34 网格 / 235 万面 / 86 MB）+ STEP/STL/SVG + 参赛 Word
.venv/Scripts/python.exe src/mars_outpost.py          # 约 60 s

# ② 叠加地形与叶菜 → 保存工程 + 出图
blender -b -P blender/overlay.py                      # 约 1.5 min

# ②' 叠加后直接出 8 秒环绕动画（PNG 序列）
blender -b -P blender/overlay.py -- --anim

# 只叠加、不出图
blender -b -P blender/overlay.py -- --no-shots
```

### 两端的职责边界

| 环节 | 谁做 | 产物 |
|---|---|---|
| 居住环 / 轭环 / 格构塔 / 滚轮 / 回转支承 | CadQuery | 在 `mars_outpost.glb` 里 |
| 温室穹顶框架 + 玻璃 + 三层水培架 | CadQuery | 同上 |
| ISRU 站 / 低温管路 / 人物 / 车辙 | CadQuery | 同上 |
| 地形（1200 m 高度场 + 54 个撞击坑 + 散石） | Blender（CAD 生成不了 10 万顶点网格） | `habitat_final.blend` |
| 叶菜（620 株程序化叶片） | Blender（CAD 里布尔/放样太慢） | 同上 |

> CAD 端已**不再输出地形/碎石**（早前两边各有一层地面，渲染会叠在一起），所有落地物直接放在 z=0，由 Blender 的地形打底。
| 相机 / 灯光 / 动画 | Blender | `exports/anim_frames/` |

> **玻璃**：CAD 导出时给 `温室玻璃 / 观察舷窗 / 相机镜片` 打上 `alphaMode=BLEND`
> （基色 alpha 0.22）+ `KHR_materials_transmission` 0.92 + `ior` 1.45，
> 所以在 Blender / 网页 / 引擎里都是透光的，能看到温室里的水培架与叶菜。

### 关键参数

- `src/mars_outpost.py` 开头「一、参数区」：导出开关、关键尺寸、场地坐标
- `blender/overlay.py` 开头「参数区」：`MODEL_SCALE`（mm→m）、`TERRAIN_SPAN`、`CROP_TIER_Z`、`CROP_CENTER`

## 参赛信息

| 项 | 内容 |
|---|---|
| 赛事 | 河北省中小学「人工智能 +」科学教育实践活动 · 探秘火星逐梦太空 |
| 赛项 | 三维设计项目（初中组，代码编程 + 三维模型综合制作） |
| 必交材料 | 可编辑源文件（`mars_outpost.py` / `.step` / `.blend`）+ Word 版作品创作说明 |
| 选交材料 | MP4 演示视频（≤50 MB，≤5 分钟） |
| 提交时间 | 12 月中旬线上提交 |

生成参赛文档：`.venv/Scripts/python.exe make_entry_docs.py`


## 环境与版本

| 组件 | 版本 | 说明 |
|---|---|---|
| Blender | 5.3.0 | 建模收尾、渲染、导出 |
| Python（`.venv`） | 3.12.14 | 项目专用环境，2026-09-05 创建 |
| cadquery | **2.8.0** | 参数化建模核心（最新版） |
| cadquery-ocp | **7.9.3.1.1** | OCCT 绑定；**不能升 8.0**，cadquery 2.8 的依赖写明 `<8.0` |
| numpy / scipy | 2.5.5 / 1.18.1 | — |
| pillow / python-docx | 13.0.0 / 1.2.0 | 生成参赛文档与缩图 |
| trame / trame-server | 4.0.0 / 4.1.3 | cadquery 可视化子模块依赖 |
| uv | **0.13.10** | 包管理，工程内副本 `_tools/uv.exe` |
| ffmpeg | 系统安装 | 渲染 PNG 序列合成 MP4 |

依赖锁定在 `requirements.txt`，回滚点 `requirements-before-2026-11-29.txt`：

```powershell
# 复现环境
uv pip install -r requirements.txt --python .venv\Scripts\python.exe
# 回滚到升级前
uv pip install -r requirements-before-2026-11-29.txt --python .venv\Scripts\python.exe
```

> **OCP 8.0 说明**：`cadquery-ocp` 最新是 8.0.1.1.0（OCCT 8），但 cadquery 2.8.0 依赖写死 `<8.0`，
> 装了会直接起不来。OCP 8 目前服务于 **build123d 0.13+** 与直接使用 OCCT 绑定的项目，
> cadquery 需等下一版适配。

## 目录结构

```
CD-CDITOR/
├─ src/
│   └─ mars_outpost.py       ← 单文件工程（2684 行）：参数 + 几何 + 设施 + 导出 + 文档
├─ docs/
│   ├─ README.md
│   ├─ 结构仿真说明.md           19 节结构与物理校核
│   ├─ 提交清单.md               参赛材料清单
│   ├─ 改造计划.md               改造过程记录
│   ├─ 演示视频脚本.md           分镜脚本（自动生成）
│   ├─ 作品创作说明_探秘火星逐梦太空.docx   参赛必交
│   ├─ 作品创作说明.docx         通用版（自动生成）
│   └─ LICENSE
├─ blender/
│   ├─ build_scene.py        ← Blender 单入口：一条命令跑完 13 个阶段 + 出图
│   ├─ v3_stage1/3/5/6/7/8.py    建模流水线各阶段
│   ├─ truss_build.py  ref_import.py  detail_pass2.py  structure_fix.py
│   ├─ crops_build2.py  hub_pedestal.py  rocket_ground.py  nozzle_fix.py
│   ├─ bug_hunt.py / 2 / 3  support_audit.py  qa3.py     质检
│   ├─ shots_v3c.py  shots_v4.py  shots_dome2.py  orbit_own.py   出图
│   └─ habitat_final.blend   终态工程（本地，不入库）
├─ exports/                 产物（本地，不入库）
│   ├─ mars_outpost.step / .stl / .glb     CAD 导出
│   ├─ mars_outpost_v3.glb                 最终高模（198 物体）
│   ├─ 赤星前哨_火星科研站.blend            参赛工程副本
│   ├─ mars_outpost_orbit.mp4              环绕动画
│   ├─ v3_*.png / v4_*.png                 定片
│   ├─ view_*.svg                          三视图
│   └─ qa_*.json                           质检报告
├─ tools/
│   ├─ requirements.txt              依赖锁定
│   └─ requirements-before-2026-11-29.txt  回滚点
├─ 参考资料/                 本地，不入库（教学素材 + 技能包 + 规则）
└─ _tools/                   本地，不入库（uv.exe）
```

## 一键运行

```bash
# ① 建模 + 导出 + 生成文档（一个文件，无外部脚本依赖）
.venv/Scripts/python.exe src/mars_outpost.py

# 只建模导出、不生成 Word
.venv/Scripts/python.exe src/mars_outpost.py   # 改 MAKE_DOCS = False

# ② Blender 高模 + 定片（一条命令跑完 13 个阶段）
blender -b -P blender/build_scene.py

# 只重出定片（复用已有 habitat_final.blend）
blender -b -P blender/build_scene.py -- --only-shots
```

**开关都在各自脚本开头的「参数区」**：`src/mars_outpost.py` 控制导出格式与文档，`blender/build_scene.py` 控制阶段范围与出图。

## 参赛信息

| 项 | 内容 |
|---|---|
| 赛事 | 河北省中小学「人工智能 +」科学教育实践活动 · 探秘火星逐梦太空 |
| 赛项 | 三维设计项目（初中组，代码编程 + 三维模型综合制作） |
| 必交材料 | 可编辑源文件（`mars_outpost.py` / `.step` / `.blend`）+ Word 版作品创作说明 |
| 选交材料 | MP4 演示视频（≤50 MB，≤5 分钟） |
| 提交时间 | 12 月中旬线上提交 |

生成参赛文档：`.venv/Scripts/python.exe make_entry_docs.py`


## 环境与版本

| 组件 | 版本 | 说明 |
|---|---|---|
| Blender | 5.3.0 | 建模收尾、渲染、导出 |
| Python（`.venv`） | 3.12.14 | 项目专用环境，2026-09-05 创建 |
| cadquery | **2.8.0** | 参数化建模核心（最新版） |
| cadquery-ocp | **7.9.3.1.1** | OCCT 绑定；**不能升 8.0**，cadquery 2.8 的依赖写明 `<8.0` |
| numpy / scipy | 2.5.5 / 1.18.1 | — |
| pillow / python-docx | 13.0.0 / 1.2.0 | 生成参赛文档与缩图 |
| trame / trame-server | 4.0.0 / 4.1.3 | cadquery 可视化子模块依赖 |
| uv | **0.13.10** | 包管理，工程内副本 `_tools/uv.exe` |
| ffmpeg | 系统安装 | 渲染 PNG 序列合成 MP4 |

依赖锁定在 `requirements.txt`，回滚点 `requirements-before-2026-11-29.txt`：

```powershell
# 复现环境
uv pip install -r requirements.txt --python .venv\Scripts\python.exe
# 回滚到升级前
uv pip install -r requirements-before-2026-11-29.txt --python .venv\Scripts\python.exe
```

> **OCP 8.0 说明**：`cadquery-ocp` 最新是 8.0.1.1.0（OCCT 8），但 cadquery 2.8.0 依赖写死 `<8.0`，
> 装了会直接起不来。OCP 8 目前服务于 **build123d 0.13+** 与直接使用 OCCT 绑定的项目，
> cadquery 需等下一版适配。

## 目录结构

```
CD-CDITOR/
├─ mars_outpost.py            CadQuery 参数化建模源码（1823 行，可重建整个基地）
├─ make_docs.py               生成 作品创作说明.docx / 演示视频脚本.md
├─ make_entry_docs.py         生成参赛版 作品创作说明_探秘火星逐梦太空.docx
├─ README.md
├─ blender/              高模与渲染脚本（27 个）+ habitat_final.blend（本地，不入库）
│   ├─ v3_stage1/3/5/6/7/8.py 建模流水线：单位统一 → 地形 → 材质 → 细节 → 车辙 → 分组
│   ├─ truss_build.py         桁架体系（轭环、滚轮、辐条桁架、发射塔、实验舱外挂桁架）
│   ├─ ref_import.py          资料模块吸收（温室穹顶、ISRU、低温管路）
│   ├─ detail_pass2.py        温室水培架与 ISRU 辅助系统
│   ├─ realism_fix2/3.py      现实性修正（落地、作物重分布、重复件清理）
│   ├─ crops_build2.py        程序化叶菜（弯曲叶片、滴灌、托架）
│   ├─ structure_fix.py       结构合理性修正（静态轭环 + 回转支承）
│   ├─ bug_hunt.py / 2 / 3    三轮共 29 项自动检查
│   ├─ support_audit.py       支撑性审查（悬空几何）
│   └─ shots_v3c/v4/dome2.py  出图；orbit_own.py 环绕动画
├─ exports/                   产物（本地，不入库；技术文档除外）
│   ├─ mars_outpost.glb       原始 CAD 导出（流水线输入）
│   ├─ mars_outpost_v3.glb    最终模型 92 MB / 198 物体
│   ├─ mars_outpost.step      通用交换格式 12 MB
│   ├─ 赤星前哨_火星科研站.blend  Blender 工程 49 MB（参赛提交用）
│   ├─ mars_outpost_orbit.mp4 环绕动画 8 s / 1080p30 / 13.6 MB
│   ├─ v3_*/v4_*.png          11 张定片 1920×1080
│   ├─ 结构仿真说明.md         结构与物理校核（17 节）
│   └─ 作品创作说明_探秘火星逐梦太空.docx / 提交清单.md / QA 报告
├─ 参考资料/                  本地，不入库
│   ├─ 董的训练资料（感谢激情赞助）/新的/   教学素材 14 个 CadQuery 脚本 + 总装 GLTF
│   ├─ 渲染参考/              render_driver.py、参考模型环绕片与抽帧
│   ├─ 技能包/                cad-skill、cadquery-llm-skill-main
│   └─ 规则/                  比赛规则、viewer.html
└─ _tools/                    本地 uv 工具（不入库）
```

> 入库内容：建模与渲染脚本、技术文档、参赛文档、QA 报告。
> 不入库：`.blend` / `.glb` / `.step` / 图片 / 视频 / `参考资料` / `_tools`。
