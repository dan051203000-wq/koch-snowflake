# -*- coding: utf-8 -*-
"""
科赫雪花 · 渲染器
==================
把"几何"和"绘制"解耦：几何只产出点集 List[(x, y)]，
渲染器实现统一的 draw(points) 接口即可消费同一份点集。

- TurtleRenderer：把点集交给 turtle 画笔，在窗口中绘制（需要图形环境）
- PILRenderer：用 Pillow 把点集画成高分辨率位图并保存（可在无界面环境运行）
"""
from typing import List, Tuple

Point = Tuple[float, float]


class Renderer:
    """渲染器接口：所有渲染器都实现 draw(points)"""

    def draw(self, points: List[Point]) -> None:  # pragma: no cover - 接口定义
        raise NotImplementedError


# ---------------------------------------------------------------- PIL 渲染
class PILRenderer(Renderer):
    """
    用 Pillow 画线并保存图片。
    采用**超采样**（先按 scale 倍画，再缩小）实现抗锯齿，线条更光滑。
    """

    def __init__(self, size: int = 1600, background="white", line_color=(37, 99, 235),
                 line_width: int = 3, scale: int = 3, margin: float = 0.08):
        self.size = size
        self.background = background
        self.line_color = line_color
        self.line_width = line_width
        self.scale = scale
        self.margin = margin

    def _transform(self, points: List[Point], radius_hint: float) -> List[Tuple[float, float]]:
        """数学坐标（y 向上、以 0 为中心）-> 画布像素坐标（y 向下）"""
        from PIL import ImageDraw
        W = self.size * self.scale
        pad = W * self.margin
        usable = W - 2 * pad
        # 以点集包围盒最大跨度做等比缩放，保证图形完整居中等比
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
        k = usable / span
        cx = (max(xs) + min(xs)) / 2
        cy = (max(ys) + min(ys)) / 2
        out = []
        for x, y in points:
            px = pad + (x - cx) * k + usable / 2
            py = pad + (cy - y) * k + usable / 2
            out.append((px, py))
        return out

    def draw(self, points: List[Point], out_path: str = None) -> str:
        from PIL import Image, ImageDraw
        W = self.size * self.scale
        img = Image.new("RGB", (W, W), self.background)
        d = ImageDraw.Draw(img)
        pix = self._transform(points, 1.0)
        d.line(pix, fill=self.line_color, width=self.line_width * self.scale, joint="curve")
        # 超采样缩小
        img = img.resize((self.size, self.size), Image.LANCZOS)
        if out_path:
            img.save(out_path)
        return out_path


# ---------------------------------------------------------------- Turtle 渲染
class TurtleRenderer(Renderer):
    """
    把同一份点集交给 turtle 画笔绘制。
    注意：需要图形界面环境；在无显示环境下会失败，调用方需自行捕获。
    """

    def __init__(self, line_color="blue", line_width: int = 2, speed: int = 0,
                 screen_size=(800, 800)):
        self.line_color = line_color
        self.line_width = line_width
        self.speed = speed
        self.screen_size = screen_size

    def draw(self, points: List[Point]) -> None:
        import turtle
        screen = turtle.Screen()
        screen.setup(*self.screen_size)
        screen.title("Koch Snowflake")
        t = turtle.Turtle()
        t.hideturtle()
        t.speed(self.speed)
        t.pencolor(self.line_color)
        t.pensize(self.line_width)
        t.penup()
        t.goto(*points[0])
        t.pendown()
        for p in points[1:]:
            t.goto(*p)
        turtle.done()
