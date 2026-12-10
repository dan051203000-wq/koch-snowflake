# -*- coding: utf-8 -*-
"""生成科赫雪花实验报告 docx"""
import os
import math
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

from koch import koch_snowflake, perimeter, segment_count, area

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
DOCS = os.path.join(BASE, "docs")
IMG_WIDTH = Cm(15.5)
CN_FONT = "宋体"
EN_FONT = "Times New Roman"


def set_run(run, size=10.5, bold=False, color=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
    if color:
        run.font.color.rgb = RGBColor(*color)


def h(doc, text, level=1):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_run(r, size={1: 16, 2: 14, 3: 12}.get(level, 12), bold=True, color=(0x1F, 0x3A, 0x5F))
    return p


def para(doc, text, size=10.5, bold=False, align=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if align:
        p.alignment = align
    r = p.add_run(text)
    set_run(r, size=size, bold=bold)
    return p


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htext in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(htext)
        set_run(r, size=9.5, bold=True)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val))
            set_run(r, size=9)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = w
    return t


def add_image(doc, path, caption, width=IMG_WIDTH):
    if os.path.exists(path):
        doc.add_picture(path, width=width)
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cp.add_run(caption)
        set_run(r, size=9, color=(0x60, 0x60, 0x60))
    else:
        para(doc, f"[缺少图片：{path}]", size=9)


def main():
    os.makedirs(DOCS, exist_ok=True)
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.54)
        sec.left_margin = Cm(2.6)
        sec.right_margin = Cm(2.6)

    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = tp.add_run("实验报告：科赫雪花的分形绘制")
    set_run(r, size=18, bold=True)
    para(doc, "课程：Python 程序设计实验\t\t姓名：张娜丹\t\t日期：2026-10-21",
         size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    h(doc, "一、实验目的", 1)
    for i, t in enumerate([
        "会用递归实现自相似图形：把一条线段按规则替换成 4 条，阶数决定递归深度。",
        "理解分形的反直觉性质：阶数增加时周长不断增长、趋于无穷，而面积收敛到有限值。",
        "掌握「几何计算」与「图形绘制」解耦的编程方法：几何用纯函数产出点集，画笔通过接口注入。",
        "实现同一份点集的双通道输出：既能用 turtle 在窗口中实时绘制，也能用 PIL 导出配图。",
    ], 1):
        para(doc, f"{i}. {t}")

    h(doc, "二、实验环境", 1)
    table(doc, ["项目", "配置"], [
        ["操作系统", "Windows"],
        ["Python 版本", "3.13"],
        ["核心依赖", "Pillow（PIL 渲染与图片拼接）、python-docx（报告）"],
        ["绘制方式", "turtle 窗口绘制 / PIL 位图导出（3 倍超采样抗锯齿）"],
        ["中文字体", "微软雅黑（拼接图标注用）"],
    ], widths=[Cm(4), Cm(11)])

    h(doc, "三、需求分析与设计", 1)
    para(doc, "实验要求用 turtle 画 0 到 4 阶的科赫雪花：把线段三等分，中间那段换成等边三角形的两条边，"
              "递归到指定阶数，三条边首尾相接围成一朵闭合的雪花。同时要求几何用纯函数计算、画笔通过接口注入，"
              "使同一份点集既能进 turtle 窗口，也能用 PIL 存成配图。")
    para(doc, "据此把程序拆成三层：", bold=True)
    para(doc, "第一层是几何层（koch.py）——只做坐标运算，输入两个端点和阶数，输出一串点；"
              "第二层是渲染层（renderers.py）——定义统一的 draw(points) 接口，"
              "TurtleRenderer 把点交给 turtle 画笔，PILRenderer 把点画成位图；"
              "第三层是主程序（main.py）——决定画到哪、存到哪，并可切换渲染器。")
    para(doc, "这样分层的好处是：几何逻辑只写一次，换输出方式时不需要改一行业务代码。")

    h(doc, "四、算法设计", 1)
    para(doc, "一次科赫替换的步骤：", bold=True)
    for i, t in enumerate([
        "把线段 p1→p2 三等分，得到 a（起点）、b（1/3 处）、d（2/3 处）、c（终点）；",
        "把 b 绕 d 旋转 60°，得到等边三角形的顶点 mid（这一步决定凸起朝外）；",
        "对 a→b、b→mid、mid→d、d→c 四段分别递归，阶数减一；",
        "阶数减到 0 时直接返回 [p1, p2]，递归终止。",
    ], 1):
        para(doc, f"（{i}）{t}")
    para(doc, "把等边三角形的三条边分别按上述规则递归，最后补回起点闭合，就得到一朵完整的科赫雪花。"
              "时间复杂度为 O(4ⁿ)，因为每阶边数变为 4 倍。")
    para(doc, "遇到的一个关键问题是凸起方向：若把峰点旋转 −60°，凸起会朝内，图形自相交成一团乱线。"
              "由于等边三角形按逆时针方向遍历时外侧恒在行进方向的右侧，统一用 +60° 旋转即可保证每一条边都向外凸起。")

    h(doc, "五、任务完成情况", 1)
    table(doc, ["任务", "完成情况"], [
        ["纯函数计算科赫曲线点集", "✅ koch_segment()"],
        ["三条边首尾相接成闭合雪花", "✅ koch_snowflake()"],
        ["0~4 阶全部生成", "✅ output/koch_0.png ~ koch_4.png"],
        ["画笔接口注入（TurtleRenderer / PILRenderer）", "✅ renderers.py"],
        ["同一份点集双通道输出", "✅ 两种渲染器共用点集"],
        ["分形性质统计（周长/边数/面积）", "✅ main.py 输出并列表"],
    ], widths=[Cm(8.5), Cm(6.5)])

    h(doc, "六、成果展示", 1)
    para(doc, "（1）0~4 阶科赫雪花对比图。阶数为 0 时是等边三角形，阶数越高，边缘的锯齿越细密：", bold=True)
    add_image(doc, os.path.join(OUT, "koch_0_to_4.png"), "图1  0~4 阶科赫雪花")

    para(doc, "（2）4 阶雪花单独成图（1200×1200，3 倍超采样抗锯齿）：", bold=True)
    add_image(doc, os.path.join(OUT, "koch_4.png"), "图2  4 阶科赫雪花", width=Cm(11))

    para(doc, "（3）分形性质统计（边长 = 1）。阶数每加 1，边数乘 4、周长乘 4/3，"
              "而面积收敛到有限值：", bold=True)
    rows = []
    for n in range(5):
        pts = koch_snowflake(n, radius=1.0)
        rows.append([n, segment_count(n), f"{perimeter(n):.4f}", len(pts), f"{area(1.0):.4f}"])
    table(doc, ["阶数 n", "边数 (3×4ⁿ)", "周长 (3×(4/3)ⁿ)", "离散点数", "面积"], rows,
          widths=[Cm(2.2), Cm(3.2), Cm(3.6), Cm(2.8), Cm(2.6)])
    para(doc, "可以看到：面积始终稳定在 0.6928（收敛值 2√3/5），而周长从 3 一路涨到 9.48 并继续趋于无穷 —— "
              "这就是「有限面积围出无限周长」的分形反直觉性质。", bold=False)

    h(doc, "七、问题与解决方法", 1)
    table(doc, ["问题", "原因", "解决方法"], [
        ["雪花画成了自相交的“树”形", "峰点旋转方向错，凸起朝内", "改为绕 2/3 点 +60° 旋转，凸起朝外"],
        ["递归后点列出现重复点", "每段递归返回值都含段首点", "拼接时跳过后续段的首点"],
        ["PIL 线条有锯齿", "PIL 的 line 不做抗锯齿", "先按 3 倍尺寸绘制再 LANCZOS 缩小"],
        ["无图形界面时 turtle 报错", "turtle 需要显示器", "默认走 PIL 导出，turtle 作为可选参数"],
        ["各阶图形大小不一致不好对比", "不同阶的包围盒跨度不同", "按点集包围盒等比重映射到画布"],
    ], widths=[Cm(4.5), Cm(5), Cm(6.5)])

    h(doc, "八、实验总结", 1)
    para(doc, "本实验用递归实现了科赫雪花，并用「几何纯函数 + 渲染器接口注入」的方式，"
              "让同一份点集可以输出到 turtle 窗口或 PIL 图片，体会到了计算与绘制分离的好处。"
              "过程中最容易出错的是凸起的旋转方向——方向弄反会得到自相交的图形，这让我意识到"
              "几何直觉必须用代码验证。最后通过统计表格直观看到了分形的核心性质："
              "面积有界而周长无界，分形维数介于 1 和 2 之间。")

    out_path = os.path.join(DOCS, "实验报告.docx")
    doc.save(out_path)
    print(f"[完成] 报告已生成：{out_path}")


if __name__ == "__main__":
    main()
