# -*- coding: utf-8 -*-
"""
科赫雪花 · 几何核心
====================
设计要点（对应实验要求）：
  1. 几何全部由**纯函数**计算，不依赖任何绘图库；
  2. 画笔通过**渲染器接口**注入（TurtleRenderer / PILRenderer），
     同一份点集既能进 turtle 窗口，也能用 PIL 存成图片；
  3. 一条线段按"三等分、中间换等边三角形两条边"递归，阶数决定深度。

坐标使用数学坐标系（y 向上），渲染器负责换算到屏幕坐标。
"""
import math
from typing import List, Tuple

Point = Tuple[float, float]


# ---------------------------------------------------------------- 基础几何
def lerp(p1: Point, p2: Point, t: float) -> Point:
    """在线段 p1->p2 上取参数 t 处的点（t=0 为 p1，t=1 为 p2）"""
    return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)


def rotate(p: Point, origin: Point, deg: float) -> Point:
    """把点 p 绕 origin 旋转 deg 度（逆时针为正）"""
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = p[0] - origin[0], p[1] - origin[1]
    return (origin[0] + dx * c - dy * s, origin[1] + dx * s + dy * c)


# ---------------------------------------------------------------- 科赫曲线
def koch_segment(p1: Point, p2: Point, order: int) -> List[Point]:
    """
    返回一条从 p1 到 p2、阶数为 order 的科赫折线的点列（含首尾点）。

    构造：把线段三等分得到 a、b、d、c 四点，
    在 b、d 之间向外作等边三角形，顶点为 mid（b 绕 d 旋转 -60° 得到）。
    然后对 ab、b-mid、mid-d、dc 四段递归。
    """
    if order == 0:
        return [p1, p2]

    a = p1
    b = lerp(p1, p2, 1 / 3)
    d = lerp(p1, p2, 2 / 3)
    c = p2
    # 等边三角形顶点：把 b 绕 d 逆时针旋转 60°，凸起朝多边形外侧
    # （三角形按逆时针方向遍历时，外侧恒在行进方向右侧，故统一 +60）
    mid = rotate(b, d, 60)

    pts = []
    for seg_a, seg_b in ((a, b), (b, mid), (mid, d), (d, c)):
        part = koch_segment(seg_a, seg_b, order - 1)
        # 去掉每段首点，避免与上一段末点重复
        pts.extend(part if not pts else part[1:])
    return pts


# ---------------------------------------------------------------- 科赫雪花
def regular_triangle(center: Point, radius: float) -> List[Point]:
    """以 center 为中心、外接圆半径 radius 的等边三角形三个顶点（一个顶点朝上）"""
    cx, cy = center
    verts = []
    for k in range(3):
        ang = math.radians(90 + k * 120)
        verts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
    return verts


def koch_snowflake(order: int, center: Point = (0.0, 0.0), radius: float = 1.0) -> List[Point]:
    """
    返回闭合科赫雪花的点列（首尾相接）。
    对等边三角形的三条边分别做科赫递归，最后闭合回起点。
    """
    verts = regular_triangle(center, radius)
    pts: List[Point] = []
    for i in range(3):
        p1, p2 = verts[i], verts[(i + 1) % 3]
        part = koch_segment(p1, p2, order)
        pts.extend(part if not pts else part[1:])
    pts.append(pts[0])          # 闭合
    return pts


# ---------------------------------------------------------------- 分形统计
def perimeter(order: int, side: float = 1.0) -> float:
    """科赫雪花周长：每条边变 4 条、长度变 1/3，故周长 = 3 * side * (4/3)^order"""
    return 3 * side * (4 / 3) ** order


def segment_count(order: int) -> int:
    """边数：每条线段 -> 4 条，故 3 * 4^order"""
    return 3 * (4 ** order)


def area(side: float = 1.0) -> float:
    """
    科赫雪花围成的面积（有限值），side 为初始等边三角形的边长。
    初始面积 A0 = (√3/4)·s²；每阶新增的小三角形总面积为上一阶的 4/9，
    故 A = A0 · (1 + 3/9 · Σ_{k=0..∞}(4/9)^k) = A0 · (1 + (1/3)·(9/5)) = (2√3/5)·s²
    """
    a0 = (math.sqrt(3) / 4) * side * side
    return a0 * (1 + (1 / 3) * (1 / (1 - 4 / 9)))
