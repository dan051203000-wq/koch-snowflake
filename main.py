# -*- coding: utf-8 -*-
"""
科赫雪花 · 主程序
==================
1. 用纯函数几何算出 0~4 阶雪花的点集；
2. 用 PILRenderer 把每一阶存成图片；
3. 额外拼一张 0~4 阶对比图，便于放进实验报告；
4. 计算并打印周长/边数/面积，展示分形的"反直觉"性质；
5. 加 --turtle 参数可在窗口中用 turtle 实时绘制（需要图形环境）。

运行：
    python main.py              # 只导出图片
    python main.py --turtle 3   # 用 turtle 窗口画 3 阶
"""
import os
import sys
import argparse

from koch import koch_snowflake, perimeter, segment_count, area
from renderers import PILRenderer

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")


def main():
    parser = argparse.ArgumentParser(description="科赫雪花")
    parser.add_argument("--turtle", type=int, default=None,
                        help="用 turtle 窗口绘制指定阶数（0-4）")
    args = parser.parse_args()

    os.makedirs(OUT, exist_ok=True)

    # ---- turtle 模式：同一份点集，换一个渲染器 ----
    if args.turtle is not None:
        from renderers import TurtleRenderer
        order = max(0, min(4, args.turtle))
        pts = koch_snowflake(order, radius=1.0)
        scaled = [(x * 250, y * 250) for x, y in pts]   # 放大到屏幕尺寸
        print(f"[turtle] 绘制 {order} 阶，共 {len(scaled)} 个点")
        TurtleRenderer(line_color="blue", line_width=2).draw(scaled)
        return

    print("=" * 58)
    print("科赫雪花 · 0~4 阶生成")
    print("=" * 58)

    images = []
    stat_rows = []
    for order in range(5):
        pts = koch_snowflake(order, radius=1.0)
        path = os.path.join(OUT, f"koch_{order}.png")
        PILRenderer(size=1200, line_color=(37, 99, 235), line_width=3).draw(pts, path)
        images.append(path)
        p = perimeter(order)
        n = segment_count(order)
        stat_rows.append((order, len(pts), n, p))
        print(f"  {order} 阶: 点数 {len(pts):>5} | 边数 {n:>5} | 周长(边长=1) {p:.4f} -> {path}")

    # ---- 拼一张 0~4 阶对比图 ----
    make_grid(images, os.path.join(OUT, "koch_0_to_4.png"))

    # ---- 分形性质 ----
    print("\n分形的反直觉性质（边长 = 1）：")
    print(f"  初始三角形面积（有限）: {area(1.0):.4f}")
    print("  阶数增加时，周长按 (4/3)^n 增长、边数按 4^n 增长，")
    print("  而面积收敛到有限值 —— 有限面积围出无限周长。")
    for order, pts_n, n, p in stat_rows:
        print(f"    n={order}: 边数={n:<4} 周长={p:.4f}")

    print(f"\n完成，产物在 {OUT}")


def make_grid(images, out_path, cols=3, cell=520, pad=18, bg=(255, 255, 255)):
    """把 0~4 阶图片拼成一张对比图"""
    from PIL import Image, ImageDraw, ImageFont
    rows = (len(images) + cols - 1) // cols
    W = cols * cell + (cols + 1) * pad
    H = rows * cell + (rows + 1) * pad + 40
    canvas = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)
    except Exception:
        font = ImageFont.load_default()
    for i, p in enumerate(images):
        im = Image.open(p).convert("RGB")
        im.thumbnail((cell, cell), Image.LANCZOS)
        r, c = divmod(i, cols)
        x = pad + c * (cell + pad) + (cell - im.width) // 2
        y = pad + 40 + r * (cell + pad) + (cell - im.height) // 2
        canvas.paste(im, (x, y))
        d.text((pad + c * (cell + pad) + 6, pad + 6 + r * (cell + pad)),
               f"阶数 {i}", fill=(30, 41, 55), font=font)
    canvas.save(out_path)
    return out_path


if __name__ == "__main__":
    main()
