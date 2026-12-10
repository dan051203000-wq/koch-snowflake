# 科赫雪花（Koch Snowflake）

用递归与分形几何绘制 0~4 阶科赫雪花。**几何用纯函数计算，画笔通过接口注入**——同一份点集既能在窗口里用 turtle 实时绘制，也能用 PIL 存成配图。

## 实验要求对应

| 要求 | 实现 |
|---|---|
| 用 turtle 画 0~4 阶科赫雪花 | `main.py --turtle N` 用 turtle 窗口绘制（需图形环境）；`main.py` 默认用 PIL 导出 0~4 阶图片 |
| 线段三等分，中间换成等边三角形两条边 | `koch.koch_segment()`：取 1/3、2/3 点，中间点旋转 60° 得峰点 |
| 递归到指定阶数 | `koch_segment(p1, p2, order)` 对四段递归 |
| 三条边首尾相接围成闭合雪花 | `koch.koch_snowflake()` 对等边三角形三边递归并闭合 |
| 几何用纯函数算 | `koch.py` 只做坐标运算，不导入任何绘图库 |
| 画笔通过接口注入 | `renderers.Renderer` 接口 + `TurtleRenderer` / `PILRenderer` |
| 同一份点集两种输出 | 几何产出 `List[(x, y)]`，两种渲染器都消费它 |

## 目录结构

```
koch-snowflake/
├── koch.py            # 几何核心：纯函数，无绘图依赖
├── renderers.py       # 渲染器接口 + TurtleRenderer + PILRenderer
├── main.py            # 主程序：导出 0~4 阶图片 / turtle 窗口绘制
├── make_report.py     # 生成实验报告 docx
├── requirements.txt
├── output/            # koch_0.png ~ koch_4.png, koch_0_to_4.png
└── docs/
    └── 实验报告.docx
```

## 快速开始

```bash
pip install -r requirements.txt

# 导出 0~4 阶图片（无需图形界面）
python main.py

# 用 turtle 窗口实时绘制 3 阶
python main.py --turtle 3
```

## 核心算法

对线段 p1→p2 做一次科赫替换：

1. 三等分，得到 a（起点）、b（1/3）、d（2/3）、c（终点）；
2. 把 b 绕 d 旋转 60°，得到等边三角形顶点 `mid`；
3. 对 a→b、b→mid、mid→d、d→c 四段递归，阶数减一；
4. 阶数为 0 时直接返回 [p1, p2]。

## 分形的反直觉性质（边长 = 1）

| 阶数 n | 边数 3×4ⁿ | 周长 3×(4/3)ⁿ |
|---|---|---|
| 0 | 3 | 3.0000 |
| 1 | 12 | 4.0000 |
| 2 | 48 | 5.3333 |
| 3 | 192 | 7.1111 |
| 4 | 768 | 9.4815 |

**面积收敛到有限值 (2√3/5 ≈ 0.6928)，周长却随阶数趋于无穷** —— 一条有限面积的曲线，可以围出无限的周长。这就是分形维数介于 1 与 2 之间的直观体现。

## 说明

- 默认图片使用 PIL 渲染，带 3 倍超采样抗锯齿，无需显示器即可生成。
- turtle 模式需要图形界面环境（Windows 本机可直接运行）。
