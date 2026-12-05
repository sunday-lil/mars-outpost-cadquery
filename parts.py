# -*- coding: utf-8 -*-
"""部件类库：把「重复传参 + 重复循环」收进类里。

对应老师要求的四点：
  1. 少写参数   —— 尺寸只在造对象时给一次，循环里只传会变的那一个
  2. 改一处生效 —— 尺寸集中在一个对象里，改它全部跟着变
  3. 代码复用   —— 同一个类可用于穹顶、实验舱、火箭等任何地方
  4. 好扩展     —— 加参数只改类内部，调用处不动

使用示例（与改造前的代码结果完全一致）：

    from parts import Hoop, Porthole, SolarArray

    hoops  = Hoop(major_r=52.0, tube_r=13.0, thickness=0.7,
                  offset_r=0.9, z=74.0).evenly(12)          # 12 道管箍
    wins, frames = Porthole(ring_r=65.0, hole_r=4.6, frame_major=5.2,
                            frame_minor=0.6, z=74.0).evenly(8)  # 8 扇舷窗
    panels, posts = SolarArray(w=46, l=70, n=5, tilt=..., base_z=26).build()
"""

import math

import cadquery as cq


# ── 内部工具：连接两点的斜杆（与主脚本 strut 完全一致的算法）──
def _strut(p0, p1, r, r_end=None):
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if r_end is None:
        body = cq.Workplane("XY").circle(r).extrude(length)
    else:
        body = (cq.Workplane("XY").circle(r)
                .workplane(offset=length).circle(r_end).loft())
    return (body
            .rotate((0, 0, 0), (0, 1, 0),
                    math.degrees(math.atan2(math.hypot(dx, dy), dz)))
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(dy, dx)))
            .translate(p0))


class Part:
    """所有部件的共同父类：提供「复制到另一个位置」的能力。"""

    def __init__(self, center=(0.0, 0.0), z=0.0):
        self.center = center          # 环心 (x, y)
        self.z = z                    # 部件所在高度

    def _polar(self, radius, angle_deg):
        """极坐标 → 直角坐标（相对环心）"""
        a = math.radians(angle_deg)
        return (self.center[0] + radius * math.cos(a),
                self.center[1] + radius * math.sin(a),
                self.z)

    def _angles(self, count, start_deg=0.0):
        """把一整圈均分成 count 份，返回各角度"""
        return [start_deg + i * 360.0 / count for i in range(count)]


class Hoop(Part):
    """环向管箍：套在环管外的一圈细圆环，用来把长管分成若干舱段。

    改造前每个调用点都要写 5 个数字：
        cq.Solid.makeTorus(R_TUBE + 0.9, 0.7).rotate(...).rotate(...).translate(...)
    改造后尺寸只在这里写一次。
    """

    def __init__(self, major_r, tube_r, thickness=0.7, offset_r=0.9,
                 z=0.0, center=(0.0, 0.0), count=12):
        super().__init__(center, z)
        self.major_r = major_r        # 环体的中心半径
        self.tube_r = tube_r          # 环管半径
        self.thickness = thickness    # 箍的截面半径
        self.offset_r = offset_r      # 箍相对环管外壁的凸出量
        self.count = count            # 均布数量

    # ── 单个箍 ──
    def at(self, angle_deg):
        """在指定方位角造一道箍"""
        r = self.tube_r + self.offset_r
        pos = self._polar(self.major_r, angle_deg)
        return (cq.Solid.makeTorus(r, self.thickness)
                .rotate((0, 0, 0), (0, 1, 0), 90)          # 立起来，绕环管
                .rotate((0, 0, 0), (0, 0, 1), angle_deg + 90)  # 转到该方位
                .translate(pos))

    # ── 一整圈 ──
    def evenly(self, count=None, start_deg=0.0):
        """均布 count 道箍（默认用构造时给的 count）"""
        n = count or self.count
        return [self.at(a) for a in self._angles(n, start_deg)]


class Porthole(Part):
    """舷窗：一个径向的通光孔 + 一圈金属窗框。

    改造前要在循环里手写两段 long 链（圆柱孔 + 环面框），
    每个数字都散在调用处。
    """

    def __init__(self, ring_r, hole_r=4.6, frame_major=5.2, frame_minor=0.6,
                 z=0.0, center=(0.0, 0.0), depth_in=1.0, depth_out=0.6,
                 count=8, start_deg=22.5):
        super().__init__(center, z)
        self.ring_r = ring_r              # 环体外缘半径
        self.hole_r = hole_r              # 窗口半径
        self.frame_major = frame_major    # 窗框环半径
        self.frame_minor = frame_minor    # 窗框截面半径
        self.depth_in = depth_in          # 孔向内伸入量
        self.depth_out = depth_out        # 孔向外伸出量
        self.count = count
        self.start_deg = start_deg

    # ── 通光孔（径向圆柱）──
    def hole(self, angle_deg):
        a = math.radians(angle_deg)
        r0 = self.ring_r - self.depth_in
        r1 = self.ring_r + self.depth_out
        p0 = (r0 * math.cos(a) + self.center[0], r0 * math.sin(a) + self.center[1], self.z)
        p1 = (r1 * math.cos(a) + self.center[0], r1 * math.sin(a) + self.center[1], self.z)
        return _strut(p0, p1, self.hole_r)

    # ── 窗框（环面）──
    def frame(self, angle_deg):
        pos = self._polar(self.ring_r - 0.2, angle_deg)
        return (cq.Solid.makeTorus(self.frame_major, self.frame_minor)
                .rotate((0, 0, 0), (0, 1, 0), 90)
                .rotate((0, 0, 0), (0, 0, 1), angle_deg)
                .translate(pos))

    # ── 一整圈 ──
    def evenly(self, count=None, start_deg=None):
        n = count or self.count
        a0 = self.start_deg if start_deg is None else start_deg
        angles = self._angles(n, a0)
        return ([self.hole(a) for a in angles],
                [self.frame(a) for a in angles])


class SolarArray(Part):
    """光伏板阵：每块 = 银色基板 + 蓝色电池片阵列 + 立柱，按倾角展开。

    改造前 build_solar() 里 3 个长链 + 3 个常量散在循环里。
    """

    def __init__(self, w=46.0, l=70.0, n=5, tilt_deg=60.0, base_z=26.0,
                 gap=12.0, board_t=3.0,
                 cells_per_row=5, cells_per_col=8,
                 cell_dx=8.0, cell_dy=8.4, cell_size=(6.4, 7.2, 1.2),
                 post_r=3.0, center=(0.0, 0.0)):
        super().__init__(center, 0.0)
        self.w, self.l, self.n = w, l, n
        self.tilt = tilt_deg
        self.base_z = base_z
        self.gap = gap
        self.board_t = board_t
        self.cells_per_row, self.cells_per_col = cells_per_row, cells_per_col
        self.cell_dx, self.cell_dy = cell_dx, cell_dy
        self.cell_size = cell_size
        self.post_r = post_r

    def board(self, index):
        """第 index 块银色基板"""
        x = index * (self.w + self.gap)
        return (cq.Workplane("XY").box(self.w, self.l, self.board_t)
                .translate((0, self.l / 2, self.board_t / 2))
                .rotate((0, 0, 0), (1, 0, 0), self.tilt)
                .translate((x, 0, self.base_z)))

    def cells(self, index):
        """第 index 块板上的电池片阵列"""
        x = index * (self.w + self.gap)
        cx, cy, cz = self.cell_size
        return (cq.Workplane("XY").workplane(offset=self.board_t)
                .center(0, self.l / 2)
                .rarray(self.cell_dx, self.cell_dy, self.cells_per_row, self.cells_per_col)
                .box(cx, cy, cz)
                .rotate((0, 0, 0), (1, 0, 0), self.tilt)
                .translate((x, 0, self.base_z)))

    def post(self, index):
        """第 index 块板的立柱（在板根正下方）"""
        x = index * (self.w + self.gap)
        return (cq.Workplane("XY").circle(self.post_r)
                .extrude(self.base_z)
                .translate((x, 0, 0)))

    def build(self):
        """一次造出全阵：返回 (电池片组, 边框+立柱组)"""
        panels = [self.cells(i) for i in range(self.n)]
        frames = []
        for i in range(self.n):
            frames.append(self.board(i))
            frames.append(self.post(i))
        return panels, frames


class Collar(Part):
    """加强箍（厚壁短圆筒）：套在圆柱舱段外面的一圈加强环。

    实验舱、火箭等圆柱体都用到，尺寸不同但做法一致。
    """

    def __init__(self, body_r, collar_h=5.0, wall=2.5, axis="Y", center=(0.0, 0.0), z=0.0):
        super().__init__(center, z)
        self.body_r = body_r
        self.collar_h = collar_h
        self.wall = wall
        self.axis = axis

    def at(self, offset_along_axis):
        """在沿轴 offset 处造一道箍"""
        plane = "YZ" if self.axis == "Y" else "XZ"
        outer = self.body_r + self.wall
        ring = (cq.Workplane(plane)
                .circle(outer).circle(self.body_r)
                .extrude(self.collar_h))
        if self.axis == "Y":
            return ring.translate((offset_along_axis, 0, 0))
        return ring.translate((0, 0, offset_along_axis))
